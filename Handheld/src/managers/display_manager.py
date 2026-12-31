import os
import subprocess
import logging
import time

DISPLAY_OUTPUT = "HDMI-A-1"
DISPLAY_TIMEOUTS = {
    "1 minute": 60,
    "5 minutes": 300,
    "10 minutes": 600,
    "15 minutes": 900,
    "Never": None
}

def set_display_power(enabled):
    command = ["wlr-randr", "--output", DISPLAY_OUTPUT, "--on" if enabled else "--off"]

    environment = os.environ.copy()
    environment["WAYLAND_DISPLAY"] = "wayland-0"
    environment["XDG_RUNTIME_DIR"] = f"/run/user/{os.getuid()}"

    try:
        logging.info(
            "Display environment: WAYLAND_DISPLAY=%s, XDG_RUNTIME_DIR=%s",
            environment.get("WAYLAND_DISPLAY"),
            environment.get("XDG_RUNTIME_DIR")
        )
        subprocess.run(command, env=environment, check=True, capture_output=True, text=True)

        return True

    except subprocess.CalledProcessError as error:
        logging.error("Failed to change display power: %s", error.stderr)
        return False

    except OSError as error:
        logging.error("Display power command failed: %s", error)
        return False

class DisplayManager:
    def __init__(self):
        self.last_activity = time.monotonic()
        self.display_on = True

    def reset_activity(self):
        self.last_activity = time.monotonic()

    def update(self, screen_timeout, keep_screen_awake):
        if keep_screen_awake or screen_timeout == "Never":
            return

        timeout = DISPLAY_TIMEOUTS.get(screen_timeout)

        if timeout is None:
            return

        if self.display_on and time.monotonic() - self.last_activity >= timeout:
            if set_display_power(False):
                self.display_on = False
                logging.info("Display turned off due to inactivity")
            else:
                self.last_activity = time.monotonic()

    def handle_activity(self, wake_on_touch):
        self.last_activity = time.monotonic()

        if not self.display_on and wake_on_touch:
            if set_display_power(True):
                self.display_on = True
                logging.info("Display awakened by touch")
                return True

        return False