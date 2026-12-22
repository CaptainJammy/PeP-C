import logging
import sys
if sys.platform == "linux":
    from evdev import InputDevice, ecodes

def initialize_touch():
    if sys.platform != "linux":
        logging.info("Touchscreen input is unavailable on this platform")
        return None

    try:
        device = InputDevice("/dev/input/event0")
        logging.info("Touchscreen initialized: %s", device.name)
        return device
    except OSError:
        logging.exception("Failed to initialize touchscreen")
        return None