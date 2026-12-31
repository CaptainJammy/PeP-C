import json
import logging
import subprocess
import platform

from pathlib import Path

DEFAULT_SETTINGS = {
    "wake_on_touch": True,
    "screen_timeout": "5 minutes",
    "auto_reconnect": True,
    "auto_start": True,
    "default_home_screen": "Home",
    "telemetry_refresh_rate": "5 seconds",
    "keep_screen_awake": False,
    "startup_delay": "None",
}

SETTINGS_FILE = Path(__file__).parent.parent.parent / "config" / "settings.json"

def load_settings():
    SETTINGS_FILE.parent.mkdir(parents=True, exist_ok=True)

    if not SETTINGS_FILE.exists():
        save_settings(DEFAULT_SETTINGS)
        return DEFAULT_SETTINGS.copy()

    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as file:
            settings = json.load(file)

        if not isinstance(settings, dict):
            raise ValueError("Settings file must contain a JSON object")

        return validate_settings(settings)
    except (json.JSONDecodeError, ValueError) as error:
        logging.warning("Invalid settings file: %s", error)
        return DEFAULT_SETTINGS.copy()

def save_settings(settings):
    SETTINGS_FILE.parent.mkdir(parents=True, exist_ok=True)

    temporary_file = SETTINGS_FILE.with_suffix(".tmp")

    try:
        settings = validate_settings(settings)
        with open(temporary_file, "w", encoding="utf-8") as file:
            json.dump(settings, file, indent=4)

        temporary_file.replace(SETTINGS_FILE)

    except OSError as error:
        logging.error("Failed to save settings: %s", error)
        raise

def validate_settings(settings):
    validated = DEFAULT_SETTINGS.copy()

    if not isinstance(settings, dict):
        return validated

    for key, default in DEFAULT_SETTINGS.items():
        value = settings.get(key, default)

        if key in ("wake_on_touch", "auto_reconnect", "auto_start", "keep_screen_awake"):
            if isinstance(value, bool):
                validated[key] = value
        elif key == "screen_timeout":
            if value in ["Never", "1 minute", "5 minutes", "10 minutes", "15 minutes"]:
                validated[key] = value
        elif key == "default_home_screen":
            if value in ["Home", "Telemetry", "Controls", "PC Status", "Settings"]:
                validated[key] = value
        elif key == "telemetry_refresh_rate":
            if value in ["1 second", "2 seconds", "5 seconds", "10 seconds"]:
                validated[key] = value
        elif key == "startup_delay":
            if value in ["None", "5 seconds", "10 seconds", "15 seconds", "30 seconds"]:
                validated[key] = value

    return validated

def set_auto_start(enabled):
    if platform.system() != "Linux":
        logging.warning("Auto-start management is only supported on Linux")
        return True

    if not isinstance(enabled, bool):
        raise ValueError("Auto-start must be a boolean")

    command = "enable" if enabled else "disable"

    try:
        subprocess.run(["systemctl", "--user", command, "pepc.service"], check=True, capture_output=True, text=True)
        return True

    except subprocess.CalledProcessError as e:
        logging.error("Failed to update auto-start: %s", e)
        return False

    except OSError as e:
        logging.error("Auto-start command failed: %s", e)
        return False

def reset_settings():
    if not set_auto_start(DEFAULT_SETTINGS["auto_start"]):
        return False

    save_settings(DEFAULT_SETTINGS)
    logging.info("Settings restored to defaults")
    return True