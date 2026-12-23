import logging
import threading
import time
from select import select
from src.network import worker
import sys
if sys.platform == "linux":
    from evdev import InputDevice, ecodes, list_devices

touch_stop_event = threading.Event()
mouse_active = threading.Event()

def initialize_touch():
    if sys.platform != "linux":
        logging.info("Touchscreen input is unavailable on this platform")
        return None

    try:
        for path in list_devices():
            candidate = InputDevice(path)

            if candidate.name == "wch Touch":
                device = candidate
                break

            candidate.close()

        else:
            raise FileNotFoundError("Touchscreen 'wch Touch' not found")
        logging.info("Touchscreen initialized: %s (%s)", device.name, device.path)
        return device
    except OSError:
        logging.exception("Failed to initialize touchscreen")
        return None

# var init for touch events
touch_slots = {}
prev_touch_slots = {}
current_slot = 0

# var init for gestures
gesture_start_time = None
gesture_start_positions = {}
gesture_max_movement = 0
gesture_type = None
gesture_inside_touchpad = False

def touch_to_screen(x, y):
    screen_x = x / 4096 * 1024
    screen_y = y / 4096 * 600
    return screen_x, screen_y

def read_touch_events(device):
    global current_slot
    global prev_touch_slots
    global gesture_start_time
    global gesture_start_positions
    global gesture_max_movement
    global gesture_type
    global gesture_inside_touchpad

    logging.info("Touch event reader started")

    try:
        while not touch_stop_event.is_set():
            readable, _, _ = select([device.fd], [], [], 0.1)

            if not readable: # reset loop
                continue

            event = device.read_one()

            if event is not None:
                logging.info(
                    "Touch event: type=%s code=%s value=%s",
                    event.type,
                    event.code,
                    event.value
                )

            if event is None: # reset loop
                continue

            if event.type == ecodes.EV_ABS: #if event is an absolute position event, read

                if event.code == ecodes.ABS_MT_SLOT:
                    current_slot = event.value

                elif event.code == ecodes.ABS_MT_TRACKING_ID:
                    logging.info("Tracking ID: %s", event.value)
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
                    logging.info("Gesture state: slots=%s, active=%s", touch_slots, mouse_active.is_set())
                    if gesture_start_time is None and touch_slots: # gesture started?
                        if mouse_active.is_set():
                            first_touch = next(iter(touch_slots.values()))
                            if first_touch["x"] is not None and first_touch["y"] is not None:
                                screen_x, screen_y = touch_to_screen(
                                    first_touch["x"],
                                    first_touch["y"]
                                )

                                gesture_inside_touchpad = (48 <= screen_x <= 976 and 221 <= screen_y <= 561)
                                logging.info(
                                    "Touch start: raw=(%s, %s), screen=(%s, %s), inside=%s, active=%s",
                                    first_touch["x"],
                                    first_touch["y"],
                                    screen_x,
                                    screen_y,
                                    gesture_inside_touchpad,
                                    mouse_active.is_set()
                                )
                        else:
                            gesture_inside_touchpad = False
                        
                        gesture_start_time = time.monotonic()
                        gesture_start_positions = {
                            slot: data.copy()
                            for slot, data in touch_slots.items()
                        }
                        gesture_max_movement = 0
                        gesture_type = len(touch_slots)

                    if gesture_type == 1 and len(touch_slots) >= 2: #If a second finger is put down
                        gesture_type = 2
                        gesture_start_time = time.monotonic()
                        gesture_start_positions = {
                            slot: data.copy()
                            for slot, data in touch_slots.items()
                        }
                        gesture_max_movement = 0


                    if gesture_start_time is not None: #calculate gesture
                        if gesture_type == 1: #If one finger down track first touch slot, else track all
                            slots_to_track = list(touch_slots)[:1]
                        else:
                            slots_to_track = list(touch_slots)

                        movement_x = []
                        movement_y = []

                        for slot in slots_to_track:
                            if slot not in prev_touch_slots:
                                continue

                            current = touch_slots[slot]
                            prev = prev_touch_slots[slot]

                            if None in (
                                prev["x"],
                                prev["y"],
                                current["x"],
                                current["y"]
                            ):
                                continue

                            movement_x.append(current["x"] - prev["x"])
                            movement_y.append(current["y"] - prev["y"])

                        dx = 0
                        dy = 0

                        if movement_x: #If x moved calculate average of all fingers moved as dx/dy (Go 8th grade geometry class! Use midpoint formula! # A One-Hit KO!)
                            dx = sum(movement_x) / len(movement_x)
                            dy = sum(movement_y) / len(movement_y)

                        movement = (dx ** 2 + dy ** 2) ** 0.5
                        gesture_max_movement = max(gesture_max_movement, movement)

                    if gesture_type == 1 and gesture_inside_touchpad and mouse_active.is_set() and (dx != 0 or dy != 0): #If one finger and we moved, add in thresholds later
                        queued = worker.queue_mouse(
                            "move_pointer",
                            {"dx": round(dx), "dy": round(dy)}
                        )

                        logging.info(
                            "Mouse movement: dx=%s, dy=%s, queued=%s",
                            round(dx), round(dy), queued
                        )

                    elif gesture_type == 2 and gesture_inside_touchpad and mouse_active.is_set() and dy != 0:
                        queued = worker.queue_mouse("scroll", {"dy": dy})
                        logging.info("Mouse scrolling: dy=%s, queued=%s", round(dy), queued)
                        
                    if not touch_slots:
                        if (
                            gesture_type == 1
                            and gesture_start_time is not None
                            and time.monotonic() - gesture_start_time < 0.25
                            and gesture_max_movement < 30
                            and gesture_inside_touchpad 
                            and mouse_active.is_set()
                        ):
                            queued = worker.queue_mouse("click", {"button": "left"})
                            logging.info("Left click queued: %s", queued)

                        if (
                            gesture_type == 2
                            and gesture_start_time is not None
                            and time.monotonic() - gesture_start_time < 0.25
                            and gesture_max_movement < 30
                            and gesture_inside_touchpad 
                            and mouse_active.is_set()
                        ):
                            queued = worker.queue_mouse("click", {"button": "right"})
                            logging.info("Right click queued: %s", queued)

                        gesture_start_time = None
                        gesture_start_positions = {}
                        gesture_max_movement = 0
                        gesture_type = None
                        gesture_inside_touchpad = False

                    prev_touch_slots = {
                        slot: data.copy()
                        for slot, data in touch_slots.items()
                    }

                    


    except OSError:
        if not touch_stop_event.is_set():
            logging.exception("Touch event reader failed")

    logging.info("Touch event reader stopped")