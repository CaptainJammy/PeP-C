import logging
import socket
import json
from .connection import create_message, parse_message, expected_response_type

# host_target = '192.168.1.171'  # Replace with the actual host address once we add configuration
# host_port = 8765

receive_buffer = bytearray()

def connect_to_server(host_target, host_port):
    socket_client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        socket_client.settimeout(5)
        socket_client.connect((host_target, host_port))
    except Exception:
        socket_client.close()
        raise
    return socket_client

def send_message(socket_client, message):
    if not isinstance(message, str):
        raise TypeError("Message must be a string.")
    if not message:
        raise ValueError("Message cannot be empty.")
    elif not message.endswith("\n"):
        message += "\n"
    message_bytes = message.encode("utf-8")
    socket_client.sendall(message_bytes)


def receive_message(socket_client, buffer):
    decoded_line = None

    while not decoded_line:
        while b'\n' not in buffer:
            
            data = socket_client.recv(4096)
            
            if not data:
                raise ConnectionError("Connection closed by the server.")
            
            buffer.extend(data)

            if len(buffer) > 64 * 1024 and b'\n' not in buffer:   # 64 KB, configurable later
                raise ValueError("Buffer exceeds maximum length.")
        
        end_index = buffer.find(b'\n')
        line = buffer[:end_index]

        if len(line) > 64 * 1024:   # 64 KB, configurable later
            raise ValueError("Buffer exceeds maximum length.")

        del buffer[:end_index + 1]
        
        decoded_line = line.decode("utf-8")
    
    return decoded_line

def send_request(socket_client, message_type, payload=None, timeout=10):
    if not isinstance(timeout, (int, float)) or isinstance(timeout, bool) or timeout <= 0:
        raise ValueError("Timeout must be a positive number.")
    
    request_message = create_message(message_type, payload)
    request_id = request_message["id"]
    request_json = json.dumps(request_message)
    send_message(socket_client, request_json)

    socket_prev_timeout = socket_client.gettimeout()
    socket_client.settimeout(timeout)

    try:
        received_message = receive_message(socket_client, receive_buffer)
        parsed_message =parse_message(received_message)

        if parsed_message is None:
            logging.error("Failed to parse received message: %s", received_message)
            raise ValueError("Failed to parse received message.")
        parsed_message_id = parsed_message.get("id")

        if parsed_message.get("id") != request_id:
            logging.error("Received response ID %s does not match request ID %s", parsed_message_id, request_id)
            raise ValueError("Response ID does not match request ID.")

        expected_type = expected_response_type.get(message_type)

        if expected_type is not None and parsed_message.get("type") != expected_type:
            raise ValueError("Unexpected response type.")

        return parsed_message
    finally:
        socket_client.settimeout(socket_prev_timeout)