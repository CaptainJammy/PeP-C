import logging
import threading
from select import select
import sys
if sys.platform == "linux":
    from evdev import InputDevice, ecodes

touch_stop_event = threading.Event()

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

touch_slots = {}
prev_touch_slots = {}
current_slot = 0

def read_touch_events(device):
    global current_slot
    global prev_touch_slots

    logging.info("Touch event reader started")

    try:
        while not touch_stop_event.is_set():
            readable, _, _ = select([device.fd], [], [], 0.1)

            if not readable: # reset loop
                continue

            event = device.read_one()

            if event is None: # reset loop
                continue

            if event.type == ecodes.EV_ABS: #if event is an absolute position event, read

                if event.code == ecodes.ABS_MT_SLOT:
                    current_slot = event.value

                elif event.code == ecodes.ABS_MT_TRACKING_ID:
                    if event.value == -1: # If finger is removed
                        touch_slots.pop(current_slot, None)
                    else: #Update current touch slot
                        touch_slots[current_slot] = {
                            "tracking_id": event.value,
                            "x": None,
                            "y": None
                        }

                elif event.code == ecodes.ABS_MT_POSITION_X: #if x pos is updated, update internally
                    if current_slot in touch_slots:
                        touch_slots[current_slot]["x"] = event.value

                elif event.code == ecodes.ABS_MT_POSITION_Y: #same with y pos
                    if current_slot in touch_slots:
                        touch_slots[current_slot]["y"] = event.value

            elif event.type == ecodes.EV_SYN:
                if event.code == ecodes.SYN_REPORT: # If event report is finished
                    for slot in touch_slots:
                        if slot not in prev_touch_slots:
                            continue

                        if None in (
                            touch_slots[slot]["x"],
                            touch_slots[slot]["y"],
                            prev_touch_slots[slot]["x"],
                            prev_touch_slots[slot]["y"]
                        ):
                            continue

                        dx = touch_slots[slot]["x"] - prev_touch_slots[slot]["x"]
                        dy = touch_slots[slot]["y"] - prev_touch_slots[slot]["y"]

                        print(f"slot {slot}: dx={dx}, dy={dy}")

                    prev_touch_slots = {
                        slot: data.copy()
                        for slot, data in touch_slots.items()
                    }
                    


    except OSError:
        if not touch_stop_event.is_set():
            logging.exception("Touch event reader failed")

    logging.info("Touch event reader stopped")