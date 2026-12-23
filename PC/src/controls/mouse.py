import pyautogui
import logging

def move_pointer(payload):
    dx = payload.get("dx")
    dy = payload.get("dy")
    try:
        pyautogui.moveRel(dx, dy)
        return {"success": True}
    except Exception:
        logging.exception("Mouse pointer movement failed")
        return {"success": False}

def click(payload):
    button = payload.get("button")

    if button not in ("left", "right"):
        return {"success": False}

    try:
        pyautogui.click(button=button)
        return {"success": True}
    except Exception:
        logging.exception("Mouse click failed")
        return {"success": False}

def scroll(payload):
    dy = payload.get("dy")
    try:
        if dy:
            pyautogui.scroll(round(dy))
        return {"success": True}
    except Exception:
        logging.exception("Mouse scroll failed")
        return {"success": False}