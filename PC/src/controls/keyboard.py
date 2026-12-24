import pyautogui
import logging
import ctypes

def key_down(payload):
    key = payload.get("key")

    if not isinstance(key, str) or key not in pyautogui.KEYBOARD_KEYS:
        return {"success": False}

    try:
        pyautogui.keyDown(key)
        return {"success": True}
    except Exception:
        logging.exception("Keyboard key down failed")
        return {"success": False}

def key_up(payload):
    key = payload.get("key")

    if not isinstance(key, str) or key not in pyautogui.KEYBOARD_KEYS:
        return {"success": False}

    try:
        pyautogui.keyUp(key)
        return {"success": True}
    except Exception:
        logging.exception("Keyboard key up failed")
        return {"success": False}

def get_caps_lock_state(payload):
    try:
        active = bool(ctypes.windll.user32.GetKeyState(0x14) & 1)
        return {"success": True, "active": active}
    except Exception:
        logging.exception("Failed to read Caps Lock state")
        return {"success": False}