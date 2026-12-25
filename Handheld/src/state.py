import json
import logging
from pathlib import Path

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

        return {
            key: state.get(key, default)
            for key, default in DEFAULT_STATE.items()
        }

    except (json.JSONDecodeError, ValueError, OSError) as e:
        logging.warning("Unable to load application state: %s", e)
        return DEFAULT_STATE.copy()

def save_state(state):
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)

    temporary_file = STATE_FILE.with_suffix(".tmp")

    with temporary_file.open("w", encoding="utf-8") as file:
        json.dump(state, file, indent=4)
        file.flush()

    temporary_file.replace(STATE_FILE)