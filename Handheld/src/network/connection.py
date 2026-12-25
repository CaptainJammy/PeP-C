import json
import logging

request_id = 0
receive_buffer = bytearray()

expected_response_type = {
    "ping": "pong",
    "get_telemetry": "telemetry",
    "get_volume": "volume",
    "set_volume": "success",
    "get_media_state": "media_state",
    "get_system_info": "system_info"
}

def create_message(message_type, payload=None):
    global request_id
    if not isinstance(message_type, str):
        raise TypeError("Message type must be a string.")
    if payload is None:
        payload = {}
    if not isinstance(payload, dict):
        raise TypeError("Payload must be a dictionary.")

    request_id += 1
    message = {
        "type": message_type,
        "id": request_id,
        "payload": payload
    }
    return message

def parse_message(message):
    if not isinstance(message, str):
        logging.error("Message must be a string.")
        return None
    try:
        parsed = json.loads(message)
    except json.JSONDecodeError:
        logging.exception("Failed to decode JSON message: %s", message)
        return None
    if not isinstance(parsed, dict):
        logging.error("Parsed message must be a dictionary.")
        return None
    if not isinstance(parsed.get("type"), str):
        logging.error("Message must contain a 'type' field.")
        return None
    elif not isinstance(parsed.get("id"), int):
        logging.error("Message must contain an 'id' field.")
        return None
    elif isinstance(parsed.get("id"), bool):
        logging.error("Message 'id' field must be an integer, not a boolean.")
        return None
    elif parsed.get("id") <= 0:
        logging.error("Message 'id' field must be a positive integer.")
        return None
    elif not isinstance(parsed.get("payload"), dict):
        logging.error("Message must contain a 'payload' field.")
        return None
    return parsed

