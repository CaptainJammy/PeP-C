import pytest
import threading
import time
import json
import socket
from unittest.mock import MagicMock

from src.network import worker



@pytest.fixture
def reset_worker_state():
    worker.shutdown_event.clear()

    with worker.state_lock:
        worker.connection_status.update({
            "connected": False,
            "pc_name": None,
            "last_error": None,
            "last_connected": None,
        })

    yield

    worker.shutdown_event.set()


def test_network_worker_rejects_invalid_host():
    with pytest.raises(ValueError):
        worker.network_worker("", 8765)

def test_network_worker_rejects_invalid_port():
    with pytest.raises(ValueError):
        worker.network_worker("127.0.0.1", 70000)

def create_test_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind(("127.0.0.1", 0))
    server.listen(1)
    server.settimeout(5)

    host, port = server.getsockname()

    return server, host, port

def receive_ping(client):
    buffer = bytearray()

    while b"\n" not in buffer:
        data = client.recv(4096)

        if not data:
            raise ConnectionError("Client Disconnected")

        buffer.extend(data)

    end_index = buffer.find(b"\n")
    message = buffer[:end_index].decode("utf-8")

    return json.loads(message)

def test_worker_connects_successfully(reset_worker_state, monkeypatch):
    fake_socket = MagicMock()

    monkeypatch.setattr(
        worker,
        "connect_to_server",
        lambda host, port: fake_socket
    )

    monkeypatch.setattr(
        worker,
        "send_request",
        lambda *args, **kwargs: {"type": "pong"}
    )

    worker_thread = threading.Thread(
        target=worker.network_worker,
        args=("127.0.0.1", 8765)
    )

    worker_thread.start()

    connected = False
    timeout = time.time() + 2

    while time.time() < timeout:
        with worker.state_lock:
            if worker.connection_status["connected"]:
                connected = True
                break
        time.sleep(0.05)

    worker.shutdown_event.set()
    worker_thread.join(timeout=3)

    assert connected
    assert not worker_thread.is_alive()

    with worker.state_lock:
        assert worker.connection_status["connected"] is False

    fake_socket.close.assert_called_once()

def test_worker_reconnects_after_disconnect(reset_worker_state, monkeypatch):
    first_socket = MagicMock()
    second_socket = MagicMock()

    sockets = [first_socket, second_socket]
    connection_attempts = 0
    ping_attempts = 0

    def mock_connect(host, port):
        nonlocal connection_attempts

        socket_client = sockets[connection_attempts]
        connection_attempts += 1

        return socket_client

    def mock_send_request(socket_client, message_type, timeout=10):
        nonlocal ping_attempts
        ping_attempts += 1

        if socket_client is first_socket:
            raise ConnectionError("Simulated connection loss.")

        worker.shutdown_event.set()
        return {"type": "pong"}

    monkeypatch.setattr(worker, "connect_to_server", mock_connect)
    monkeypatch.setattr(worker, "send_request", mock_send_request)

    monkeypatch.setattr(
        worker.shutdown_event,
        "wait",
        lambda timeout=None: worker.shutdown_event.is_set()
    )

    worker_thread = threading.Thread(
        target=worker.network_worker,
        args=("127.0.0.1", 8765)
    )

    worker_thread.start()
    worker_thread.join(timeout=3)

    assert not worker_thread.is_alive()
    assert connection_attempts == 2
    assert ping_attempts == 2

    first_socket.close.assert_called_once()
    second_socket.close.assert_called_once()

    with worker.state_lock:
        assert worker.connection_status["connected"] is False
        assert worker.connection_status["last_error"] is None


def test_worker_shuts_down_cleanly(reset_worker_state, monkeypatch):
    fake_socket = MagicMock()

    monkeypatch.setattr(
        worker,
        "connect_to_server",
        lambda host, port: fake_socket
    )

    def mock_send_request(*args, **kwargs):
        worker.shutdown_event.set()
        return {"type": "pong"}

    monkeypatch.setattr(
        worker,
        "send_request",
        mock_send_request
    )

    worker_thread = threading.Thread(
        target=worker.network_worker,
        args=("127.0.0.1", 8765)
    )

    worker_thread.start()
    worker_thread.join(timeout=3)

    assert not worker_thread.is_alive()

    fake_socket.close.assert_called_once()

    with worker.state_lock:
        assert worker.connection_status["connected"] is False

def test_worker_tcp_connection(reset_worker_state):
    server, host, port = create_test_server()

    def server_worker():
        client, address = server.accept()

        with client:
            request = receive_ping(client)

            assert request["type"] == "ping"

            response = {
                "type": "pong",
                "id": request["id"],
                "payload": {}
            }

            client.sendall(
                (json.dumps(response) + "\n").encode("utf-8")
            )

    server_thread = threading.Thread(target=server_worker)
    server_thread.start()

    worker_thread = threading.Thread(
        target = worker.network_worker,
        args=(host, port)
    )

    try:
        worker_thread.start()

        connected = False
        timeout = time.time() + 3

        while time.time() < timeout:
            with worker.state_lock:
                if worker.connection_status["connected"]:
                    connected = True
                    break

            time.sleep(0.05)

        assert connected

    finally:
        worker.shutdown_event.set()
        worker_thread.join(timeout=3)
        server_thread.join(timeout=3)
        server.close()

    assert not worker_thread.is_alive()
    assert not server_thread.is_alive()


def test_worker_tcp_reconnects_after_disconnect(reset_worker_state):
    server, host, port = create_test_server()
    server.settimeout(12)

    first_connection = threading.Event()
    second_connection = threading.Event()
    allow_second_response = threading.Event()
    second_ping_received = threading.Event()

    server_errors = []

    def server_worker():
        try:
            client, address = server.accept()

            with client:
                request = receive_ping(client)
                assert request["type"] == "ping"

                first_connection.set()

            client, address = server.accept()

            with client:
                request = receive_ping(client)
                assert request["type"] == "ping"

                second_connection.set()

                if not allow_second_response.wait(timeout=5):
                    raise TimeoutError("Test did not authorize second response")

                response = {
                    "type": "pong",
                    "id": request["id"],
                    "payload": {}
                }

                client.sendall(
                    (json.dumps(response) + "\n").encode("utf-8")
                )

                request = receive_ping(client)
                assert request["type"] == "ping"
                second_ping_received.set()

        except Exception as e:
            server_errors.append(e)

    server_thread = threading.Thread(target=server_worker)
    server_thread.start()

    worker_thread = threading.Thread(
        target = worker.network_worker,
        args=(host, port)
    )

    try:
        worker_thread.start()

        assert first_connection.wait(timeout=3), "First connection failed"
        assert not server_errors, server_errors
        assert second_connection.wait(timeout=10), "Worker did not reconnect."

        allow_second_response.set()

        assert second_ping_received.wait(timeout=5), "Worker did not process the second pong and send another ping"

        connected = False
        timeout = time.time() + 3

        while time.time() < timeout:
            with worker.state_lock:
                if worker.connection_status["connected"]:
                    connected = True
                    break

            time.sleep(0.05)

        assert connected, "Worker did not restore connected status"

    finally:
        worker.shutdown_event.set()
        allow_second_response.set()

        worker_thread.join(timeout=3)
        server_thread.join(timeout=3)
        server.close()

    assert not worker_thread.is_alive()
    assert not server_thread.is_alive()
    assert not server_errors, server_errors

    with worker.state_lock:
        assert worker.connection_status["connected"] is False