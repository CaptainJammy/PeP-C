import pyautogui
import logging

def key_down(payload):
    key = payload.get("key")

    if not isinstance(key, str) or key not in pyautogui.KEYBOARD_KEYS:
        return {"success": False}

    try:
        pyautogui.keydown(key)
        return {"success": True}
    except Exception:
        logging.exception("Keyboard key down failed")
        return {"success": False}

def key_up(payload):
    key = payload.get("key")

    if not isinstance(key, str) or key not in pyautogui.KEYBOARD_KEYS:
        return {"success": False}

    try:
        pyautogui.keyup(key)
        return {"success": True}
    except Exception:
        logging.exception("Keyboard key up failed")
        return {"success": False}