import json
import logging
from pathlib import Path

CONFIG_FILE = Path(__file__).parent.parent.parent / "config" / "connections.json"

print("Connection config path:", CONFIG_FILE)
print("Connection config exists:", CONFIG_FILE.exists())

def load_connections():
    default_config = {
        "connections": [],
        "active_connection": None
    }

    try:
        with CONFIG_FILE.open("r", encoding="utf-8") as file:
            config = json.load(file)

        if not isinstance(config, dict):
            raise ValueError("Configuration must be a JSON object")

        connections = config.get("connections")
        active_connection = config.get("active_connection")

        if not isinstance(connections, list):
            raise ValueError("Connections must be a list")

        if active_connection is not None and not isinstance(active_connection, str):
            raise ValueError("Active connection must be a string or None")

        validated_connections = []

        for connection in connections:
            if not isinstance(connection, dict):
                raise ValueError("Each connection must be an object")

            pc_name = connection.get("pc_name")
            host = connection.get("host")
            port = connection.get("port")

            if not isinstance(pc_name, str) or not pc_name.strip():
                raise ValueError("PC name must be a nonempty string")

            if not isinstance(host, str) or not host.strip():
                raise ValueError(f"Invalid host for connection '{pc_name}'")

            if not isinstance(port, int) or isinstance(port, bool) or not 1 <= port <= 65535:
                raise ValueError(f"Invalid port for connection '{pc_name}'")

            validated_connections.append({
                "pc_name": pc_name,
                "host": host,
                "port": port
            })

        connection_names = [connection["pc_name"] for connection in validated_connections]

        if len(connection_names) != len(set(connection_names)):
            raise ValueError("Duplicate connection names found")

        if active_connection is not None and active_connection not in connection_names:
            raise ValueError("Active connection does not exist")

        return {
            "connections": validated_connections,
            "active_connection": active_connection
        }

    except FileNotFoundError:
        logging.warning("Connection configuration not found. Using default configuration")
    except (json.JSONDecodeError, ValueError) as e:
        logging.error("Invalid connection configuration: %s", e)

    return default_config

def save_connections(config):
    CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)

    temp_file = CONFIG_FILE.with_suffix(".tmp")

    try:
        with temp_file.open("w", encoding="utf-8") as file:
            json.dump(config, file, indent=4)

        temp_file.replace(CONFIG_FILE)

        return True
    except OSError as e:
        logging.error("Unable to save connection configuration: %s", e)

        if temp_file.exists():
            temp_file.unlink()

        return False

def get_active_connection():
    config = load_connections()
    active_name = config["active_connection"]

    if active_name is None:
        return None

    for connection in config["connections"]:
        if connection["pc_name"] == active_name:
            return connection

    return None

def set_active_connection(pc_name):
    config = load_connections()

    if not any(connection["pc_name"] == pc_name for connection in config["connections"]):
        logging.warning("Connection '%s' does not exist", pc_name)
        return False

    config["active_connection"] = pc_name

    return save_connections(config)