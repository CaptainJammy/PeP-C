import json
import logging
from pathlib import Path
from datetime import datetime

STATE_FILE = Path(__file__).parent.parent / "data" / "state.json"

DEFAULT_STATE = {
    "last_connected": None,
    "last_pc_name": None
}


def load_state():
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)

    if not STATE_FILE.exists():
        save_state(DEFAULT_STATE)
        return DEFAULT_STATE.copy()

    try:
        with STATE_FILE.open("r", encoding="utf-8") as file:
            state = json.load(file)

        if not isinstance(state, dict):
            raise ValueError("State file must contain a JSON object")

        last_connected = state.get("last_connected")
        last_pc_name = state.get("last_pc_name")

        if last_connected is not None and (not isinstance(last_connected, (int, float)) or isinstance(last_connected, bool)):
            raise ValueError("Invalid last_connected value")

        if last_pc_name is not None and not isinstance(last_pc_name, str):
            raise ValueError("Invalid last_pc_name value")

        return {
            "last_connected": last_connected,
            "last_pc_name": last_pc_name
        }

    except (json.JSONDecodeError, ValueError) as e:
        backup_file = STATE_FILE.with_name(f"state-corrupted-{datetime.now().strftime('%Y%m%d-%H%M%S')}.json")

        try:
            STATE_FILE.replace(backup_file)
            logging.warning("Corrupted state file backed up to %s", backup_file)
            logging.warning("Invalid application state: %s", e)
        except OSError as backup_error:
            logging.error("Unable to back up corrupted file: %s", backup_error)
        return DEFAULT_STATE.copy()

def save_state(state):
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)

    temporary_file = STATE_FILE.with_suffix(".tmp")

    with temporary_file.open("w", encoding="utf-8") as file:
        json.dump(state, file, indent=4)
        file.flush()

    temporary_file.replace(STATE_FILE)