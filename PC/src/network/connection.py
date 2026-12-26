import logging
import json
import socket
import ctypes
from ..telemetry import get_cached_telemetry
from ..controls import media, mouse, keyboard
from ..system_info import get_system_info

def create_response(message_type, request_id, payload=None):
    if payload is None:
        payload = {}
    if not isinstance(message_type, str):
        raise TypeError("Message type must be a string.")
    if message_type.strip() == "":
        raise ValueError("Message type cannot be empty.")
    if not isinstance(payload, dict):
        raise TypeError("Payload must be a dictionary")
    message = {
        "type": message_type,
        "id": request_id,
        "payload": payload
    }
    return message

def handle_ping(payload):
    return {"pc_name": socket.gethostname()}

def handle_get_telemetry(payload):
    return get_cached_telemetry()

def handle_get_volume(payload):
    return {"volume": media.get_volume()}

def handle_get_media_state(payload):
    return {
        **media.media_state,
        "muted":media.get_mute_state()
    }

def handle_sleep(payload):
    ctypes.windll.powrprof.SetSuspendState(False, False, False)
    return {"success": True}

def handle_restart(payload):
    return {"success": True, "shutdown_action": "restart"}

def handle_shutdown(payload):
    return {"success": True, "shutdown_action": "shutdown"}

def handle_get_system_info(payload):
    return get_system_info()

handlers = {
    "ping": handle_ping,
    "get_telemetry": handle_get_telemetry,
    "media_play_pause": media.play_pause,
    "media_previous": media.previous_track,
    "media_next": media.next_track,
    "media_mute": media.mute,
    "get_volume": handle_get_volume,
    "set_volume": media.set_volume,
    "get_media_state": handle_get_media_state,
    "sleep": handle_sleep,
    "restart": handle_restart,
    "shutdown": handle_shutdown,
    "move_pointer": mouse.move_pointer,
    "click": mouse.click,
    "scroll": mouse.scroll,
    "key_down": keyboard.key_down,
    "key_up": keyboard.key_up,
    "get_caps_lock_state": keyboard.get_caps_lock_state,
    "get_system_info": handle_get_system_info,
}

response_types = {
    "ping": "pong",
    "get_telemetry": "telemetry",
    "media_play_pause": "success",
    "media_previous": "success",
    "media_next": "success",
    "media_mute": "success",
    "get_volume": "volume",
    "set_volume": "success",
    "get_media_state": "media_state",
    "sleep": "success",
    "restart": "success",
    "shutdown": "success",
    "move_pointer": "success",
    "click": "success",
    "scroll": "success",
    "key_down": "success",
    "key_up": "success",
    "get_caps_lock_state": "success",
    "get_system_info": "system_info",
}


def process_message(message): # Only feed previously validated messages, otherwise unexpected errors will occur.
    request_id = message.get("id")
    try:
        handler = handlers.get(message["type"])
        if handler is None:
            payload = {
                "error": True,
                "code": "UNKNOWN_MESSAGE_TYPE",
                "description": "Unknown or invalid message type."
            }
            return create_response("error", request_id, payload)
        result = handler(message["payload"])
        if not isinstance(result, dict):
            payload = {
                "error": True,
                "code": "INTERNAL_ERROR",
                "description": "Message handler suffered an error."
            }
            return create_response("error", request_id, payload)
        response_type = response_types.get(message["type"])
        if response_type is None:
            payload = {
                "error": True,
                "code": "INTERNAL_ERROR",
                "description": "No response type was found."
            }
            return create_response("error", request_id, payload)
        return create_response(response_type, request_id, result)
        
    except Exception:
        payload = {
            "error": True,
            "code": "INTERNAL_ERROR",
            "description": "Message processor suffered an error."
        }
        logging.exception("Message processor suffered an error.")
        return create_response("error", request_id, payload) 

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
    message_type = parsed.get("type")
    if not isinstance(message_type, str):
        logging.error("Message must contain a 'type' field.")
        return None
    if not message_type.strip():
        logging.error("Message type cannot be empty")
        return None
    if not isinstance(parsed.get("id"), int):
        logging.error("Message must contain an 'id' field.")
        return None
    if isinstance(parsed.get("id"), bool):
        logging.error("Message 'id' field must be an integer, not a boolean.")
        return None
    if parsed.get("id") <= 0:
        logging.error("Message 'id' field must be a positive integer.")
        return None
    if not isinstance(parsed.get("payload"), dict):
        logging.error("Message 'payload' field must be a dictionary")
        return None
    return parsed
