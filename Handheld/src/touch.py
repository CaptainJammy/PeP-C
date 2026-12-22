import logging
import sys
if sys.platform == "linux":
    from evdev import InputDevice, ecodes

def initialize_touch():
    if sys.platform != "linux":
        logging.info("Touchscreen input is unavailable on this platform")
        return None