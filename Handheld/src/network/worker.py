import logging
import queue
import threading
import time
from .client import connect_to_server, send_request
from ..state import load_state, save_state
from src.managers.settings_manager import load_settings

class ConnectionSwitch(Exception):
    """Raised when the active PC connection changes."""

connection_status = {
    "connected": False,
    "pc_name": None,
    "host": None,
    "port": None,
    "last_error": None,
    "last_connected": None,
    "latency": None
}

telemetry_status = {
    "cpu": {},
    "memory": {},
    "gpu": {},
    "storage": {},
    "network": {},
    "last_updated": None,
    "available": False,
    "refresh_interval": 5
}

system_info_status = {
    "os": None,
    "os_version": None,
    "architecture": None,
    "processor": None,
    "gpu": None,
    "machine": None,
    "available": False,
    "version": None,
}

saved_state = load_state()

connection_status["last_connected"] = saved_state["last_connected"]
connection_status["pc_name"] = saved_state["last_pc_name"]

telemetry_queue = queue.Queue()
command_queue = queue.Queue()
volume_queue = queue.Queue()
media_state_queue = queue.Queue()
mouse_queue = queue.Queue()
keyboard_queue = queue.Queue()
connection_queue = queue.Queue()

shutdown_event = threading.Event()

state_lock = threading.Lock()

def auto_reconnect_enabled():
    settings = load_settings()
    return settings.get("auto_reconnect", True)

def get_telemetry_refresh_interval():
    settings = load_settings()
    refresh_rate = settings.get("telemetry_refresh_rate", "5 seconds")

    refresh_intervals = {
        "1 second": 1,
        "2 seconds": 2,
        "5 seconds": 5,
        "10 seconds": 10,
    }

    return refresh_intervals.get(refresh_rate, 5)

def is_valid_connection(connection):
    if not isinstance(connection, dict):
        return False

    pc_name = connection.get("pc_name")
    host = connection.get("host")
    port = connection.get("port")

    return (
        isinstance(pc_name, str)
        and bool(pc_name.strip())
        and isinstance(host, str)
        and bool(host.strip())
        and isinstance(port, int)
        and not isinstance(port, bool)
        and 1 <= port <= 65535
    )

def queue_command(message_type, payload=None):
    if not isinstance(message_type, str) or not message_type.strip():
        raise ValueError ("Message type must be a nonempty string")

    if payload is None:
        payload = {}

    if not isinstance(payload, dict):
        raise TypeError("Payload must be a dictionary")

    with state_lock:
        if not connection_status["connected"]:
            return False

    command_queue.put({
        "type": message_type,
        "payload": payload
    })

    return True

def get_telemetry_status():
    with state_lock:
        return telemetry_status.copy()

def get_connection_status():
    with state_lock:
        return connection_status.copy()

def get_system_info_status():
    with state_lock:
        return system_info_status.copy()

def queue_mouse(message_type, payload):
    if message_type not in ("move_pointer", "click", "scroll"):
        raise ValueError(f"Invalid mouse command: {message_type}")

    if not isinstance(payload, dict):
        raise TypeError("Payload must be a dictionary")

    with state_lock:
        if not connection_status["connected"]:
            return False

    mouse_queue.put({
        "type": message_type,
        "payload": payload
    })

    return True

def queue_keyboard(message_type, payload):
    if message_type not in ("key_down", "key_up"):
        raise ValueError(f"Invalid keyboard command: {message_type}")

    if not isinstance(payload, dict):
        raise TypeError("Payload must be a dictionary")

    with state_lock:
        if not connection_status["connected"]:
            return False

    keyboard_queue.put({
        "type": message_type,
        "payload": payload
    })

    return True

def network_worker(host, port):
    if not isinstance(host, str) or not host.strip():
        raise ValueError("Host must be a nonempty string.")
    if not isinstance(port, int) or isinstance(port, bool) or not 1 <= port <= 65535:
        raise ValueError("Port must be an integer between 1 and 65535.")
    logging.info("Network worker started")

    try:
        while not shutdown_event.is_set():
            connection_switched = False
            logging.info("Attempting to connect to pc...")

            socket_client = None
            try:
                socket_client = connect_to_server(host, port)

                logging.info("Connected to PC.")

                response = send_request(socket_client, "get_caps_lock_state", timeout=5)
                if response.get("type") != "success" or not response.get("payload", {}).get("success"):
                    raise ConnectionError("Unable to retrieve Caps Lock state")

                caps_lock_active = response["payload"].get("active")

                if caps_lock_active:
                    key_down_response = send_request(socket_client, "key_down", {"key": "capslock"}, timeout=5)

                    if key_down_response.get("type") != "success" or not key_down_response.get("payload", {}).get("success"):
                        raise ConnectionError("Unable to turn Caps Lock off")

                    key_up_response = send_request(socket_client, "key_up", {"key": "capslock"}, timeout=5)

                    if key_up_response.get("type") != "success" or not key_up_response.get("payload", {}).get("success"):
                        raise ConnectionError("Unable to release Caps Lock")

                    logging.info("Caps Lock was enabled on PC. Turned it off")
                else:
                    logging.info("Caps Lock was already disabled on PC.")

                with state_lock:
                    connection_status["connected"] = True
                    connection_status["last_error"] = None
                    connection_status["last_connected"] = time.time()
                    connection_status["host"] = host
                    connection_status["port"] = port

                save_state({
                    "last_connected": connection_status["last_connected"],
                    "last_pc_name": connection_status["pc_name"]
                })

                command_queue.put({
                    "type": "get_volume",
                    "payload": {}
                })
                command_queue.put({
                    "type": "get_system_info",
                    "payload": {}
                })

                last_telemetry_request = 0
                last_ping = 0
                last_media_state_request = 0
                last_mouse_update = 0

                while not shutdown_event.is_set():
                    current_time = time.monotonic()

                    try:
                        new_connection = connection_queue.get_nowait()
                    except queue.Empty:
                        new_connection = None

                    if new_connection is not None:
                        if is_valid_connection(new_connection):
                            host = new_connection["host"]
                            port = new_connection["port"]
                            logging.info("Connection switch requested: %s", new_connection["pc_name"])
                            connection_switched = True

                            with state_lock:
                                connection_status["pc_name"] = None
                                connection_status["latency"] = None

                                telemetry_status.update({
                                    "cpu": {},
                                    "memory": {},
                                    "gpu": {},
                                    "storage": {},
                                    "network": {},
                                    "last_updated": None,
                                    "available": False
                                })

                                system_info_status.update({
                                    "os": None,
                                    "os_version": None,
                                    "architecture": None,
                                    "processor": None,
                                    "gpu": None,
                                    "machine": None,
                                    "available": False,
                                    "version": None
                                })

                            raise ConnectionSwitch

                        logging.warning("Ignoring invalid connection switch request")

                    if current_time - last_ping >= 2:
                        ping_start = time.perf_counter()

                        response = send_request(socket_client, "ping", timeout=5)

                        latency = (time.perf_counter() - ping_start) * 1000

                        if response.get("type") != "pong":
                            raise ConnectionError("Unexpected ping response.")

                        with state_lock:
                            connection_status["latency"] = latency
                        last_ping = time.monotonic()

                        pc_name = response.get("payload", {}).get("pc_name")

                        if isinstance(pc_name, str) and pc_name.strip():
                            with state_lock:
                                last_connected = connection_status["last_connected"]
                                connection_status["pc_name"] = pc_name

                            if saved_state["last_pc_name"] != pc_name:
                                saved_state["last_pc_name"] = pc_name


                            save_state({
                                "last_connected": last_connected,
                                "last_pc_name": pc_name
                            })

                        logging.info("PC connection healthy")

                    while True:
                        try:
                            command = command_queue.get_nowait()
                        except queue.Empty:
                            break

                        try:
                            response = send_request(
                                socket_client,
                                command["type"],
                                command["payload"],
                                timeout=5
                            )

                            if response.get("type") == "error":
                                logging.warning("PC rejected command %s", response.get("payload", {}))

                            else:
                                logging.info("Command %s processed", command["type"])

                                if command["type"] == "get_volume":
                                    if response.get("type") == "volume":
                                        volume_queue.put(response.get("payload", {}))
                                    else:
                                        logging.warning("Unexpected volume response")

                                elif command["type"] == "set_volume":
                                    if response.get("type") == "success":
                                        command_queue.put({
                                            "type": "get_volume",
                                            "payload": {}
                                        })
                                    else:
                                        logging.warning("Unexpected volume set response")
                                elif command["type"] == "get_media_state":
                                    if response.get("type") == "media_state":
                                        media_state_queue.put(response.get("payload", {}))
                                    else:
                                        logging.warning("Unexpected media state response")
                                elif command["type"] == "get_system_info":
                                    if response.get("type") == "system_info":
                                        system_info_data = response.get("payload", {})

                                        with state_lock:
                                            system_info_status.update(system_info_data)
                                            system_info_status["available"] = True

                                        logging.info("System information recieved successfully")
                                    else:
                                        logging.warning("Unexpected system information response")


                        except (OSError, ValueError) as e:
                            logging.warning("Command failed: %s", e)
                            raise

                    if current_time - last_telemetry_request >= get_telemetry_refresh_interval():
                        last_telemetry_request = current_time

                        response = send_request(socket_client, "get_telemetry", timeout=5)

                        if response.get("type") == "telemetry":
                            telemetry_data = response.get("payload", {})

                            with state_lock:
                                telemetry_status.update(telemetry_data)
                                telemetry_status["last_updated"] = time.time()
                                telemetry_status["available"] = True

                            telemetry_queue.put({
                                "type": "telemetry_update",
                                "payload": get_telemetry_status()
                            })
                        else:
                            logging.warning("Recieved unexpected telemetry response")

                    if current_time - last_media_state_request >= 0.35:
                        last_media_state_request = current_time

                        command_queue.put({
                            "type": "get_media_state",
                            "payload": {}
                        })

                    if current_time - last_mouse_update >= 1 / 30:
                        last_mouse_update = current_time

                        mouse_commands = []

                        while True:
                            try:
                                mouse_commands.append(mouse_queue.get_nowait())
                            except queue.Empty:
                                break

                        if mouse_commands:
                            mov_x = 0
                            mov_y = 0
                            scroll_y = 0.0
                            pending_commands = []

                            for command in mouse_commands:
                                if command["type"] == "move_pointer":
                                    mov_x += command["payload"].get("dx", 0)
                                    mov_y += command["payload"].get("dy", 0)
                                elif command["type"] == "scroll":
                                    scroll_y += command["payload"].get("dy", 0)
                                else:
                                    pending_commands.append(command)

                            if mov_x or mov_y:
                                pending_commands.insert(0, {
                                        "type": "move_pointer",
                                        "payload": {"dx": mov_x, "dy": mov_y}
                                    })
                            if scroll_y:
                                pending_commands.insert(0, {
                                    "type": "scroll",
                                    "payload": {"dy": scroll_y}
                                })

                            for command in pending_commands:
                                try:
                                    response = send_request(
                                        socket_client,
                                        command["type"],
                                        command["payload"],
                                        timeout=5
                                    )

                                    if response.get("type") == "error":
                                        logging.warning("Mouse command failed: %s", response.get("payload", {}))
                                except (OSError, ValueError) as e:
                                    logging.warning("Mouse command failed: %s", e)
                                    raise

                    while True:
                        try:
                            command = keyboard_queue.get_nowait()
                        except queue.Empty:
                            break

                        try:
                            response = send_request(socket_client, command["type"], command["payload"], timeout=5)
                            if response.get("type") != "success":
                                logging.warning("Keyboard command %s returned unexpected response", command["type"], response)
                            elif not response.get("payload", {}).get("success", False):
                                logging.warning("Keyboard command %s failed on PC: key = %s", command["type"], command["payload"].get("key"))
                            else:
                                logging.info("Keyboard command %s succeeded: key=%s", command["type"], command["payload"].get("key"))
                        except (OSError, ValueError) as e:
                            logging.warning("Keyboard command failed: %s", e)
                            raise

                    shutdown_event.wait(0.1)

            except OSError as e:
                with state_lock:
                    connection_status["connected"] = False
                    connection_status["last_error"] = str(e)
                    connection_status["latency"] = None

                logging.warning("Unable to connect to PC: %s", e)

            except ValueError as e:
                with state_lock:
                    connection_status["connected"] = False
                    connection_status["last_error"] = str(e)

                logging.warning("Invalid network response: %s", e)

            except ConnectionSwitch:
                logging.info("Switching to connection: %s:%s", host, port)

            finally:
                if socket_client:
                    socket_client.close()
                    socket_client = None

                with state_lock:
                    connection_status["connected"] = False

            if connection_switched:
                continue

            try:
                new_connection = connection_queue.get(timeout=0.1)

                while True:
                    try:
                        new_connection = connection_queue.get_nowait()
                    except queue.Empty:
                        break
            except queue.Empty:
                if not auto_reconnect_enabled():
                    while not shutdown_event.is_set() and not auto_reconnect_enabled():
                        try:
                            new_connection = connection_queue.get(timeout=0.5)
                            break
                        except queue.Empty:
                            continue
                    else:
                        continue
                else:
                    shutdown_event.wait(4.9)
                    continue

            if shutdown_event.is_set():
                break

            if is_valid_connection(new_connection):
                host = new_connection["host"]
                port = new_connection["port"]

                with state_lock:
                    connection_status["pc_name"] = None
                    connection_status["latency"] = None

                    telemetry_status.update({
                        "cpu": {},
                        "memory": {},
                        "gpu": {},
                        "storage": {},
                        "network": {},
                        "last_updated": None,
                        "available": False
                    })

                    system_info_status.update({
                        "os": None,
                        "os_version": None,
                        "architecture": None,
                        "processor": None,
                        "gpu": None,
                        "machine": None,
                        "available": False,
                        "version": None
                    })
                logging.info("Connection switch requested: %s", new_connection["pc_name"])
            else:
                logging.warning("Ignoring invalid connection switch request")
    finally:
        with state_lock:
            connection_status["connected"] = False

    logging.info("Network worker stopped")




