import json
import logging
import re
from pathlib import Path

def load_config():
    config_path = Path(__file__).resolve().parent.parent / "config" / "config.json"

    default_config = {
    "app_name": "PeP-C Handheld",
    "log_level": "INFO",
    "pc": {
        "host": "192.168.1.201",
        "port": 8765,
        "mac_address": None
    }
}

    if not config_path.exists():
        config_path.parent.mkdir(parents=True, exist_ok=True)

        with config_path.open("w", encoding="utf-8") as file:
            json.dump(default_config, file, indent=4)

        return default_config

    with config_path.open("r", encoding="utf-8") as file:
        return json.load(file)

def setup_logging(level=logging.INFO):
    log_path = Path(__file__).resolve().parent.parent / "logs" / "app.log"

    if not log_path.parent.exists():
        log_path.parent.mkdir(parents=True, exist_ok=True)

    file_handler = logging.FileHandler(log_path, encoding="utf-8", mode="a")

    console_handler = logging.StreamHandler()

    formatter = logging.Formatter(
       "%(asctime)s | %(levelname)s | %(message)s"
    )
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)

    logging.basicConfig(
        level=level,
        handlers=[file_handler, console_handler]
    )

def initialize():
    setup_logging()

    try:
        config = load_config()

        if not isinstance(config, dict):
            raise ValueError("Configuration must be set to a JSON object.")
        if not isinstance(config.get("app_name"), str):
            raise ValueError("'app_name' must be a string.")
        
        log_level = config.get("log_level", "INFO")
        if not isinstance(log_level, str):
            raise ValueError("'log_level' must be a string.")

        pc = config.get("pc")
        if not isinstance(pc, dict):
            raise ValueError("'pc' must be a dictionary.")

        host = pc.get("host")
        if not isinstance(host, str) or not host.strip():
            raise ValueError("'host' must be a nonempty string.")

        port = pc.get("port")
        if not isinstance(port, int) or isinstance(port,bool) or not 1<= port <= 65535:
            raise ValueError("'port' must be an integer between 1 and 65535.")

        mac_address = pc.get("mac_address")
        if mac_address is not None:
            if not isinstance(mac_address, str):
                raise ValueError("'mac_address' must be a string or null")
            mac_address = mac_address.strip()
            if not re.fullmatch(r"[0-9A-Fa-f]{2}(:[0-9A-Fa-f]{2}){5}", mac_address):
                raise ValueError("'mac_address' must be a valid MAC address.")

        level = getattr(logging, log_level.upper(), None)

        valid_levels = [logging.DEBUG, logging.INFO, logging.WARNING, logging.ERROR, logging.CRITICAL]

        if level not in valid_levels:
            raise ValueError(f"Invalid log level: {config.get('log_level')}")
        logging.getLogger().setLevel(level)
        logging.info("%s initialized successfully", config["app_name"])
        return config

    except (OSError, json.JSONDecodeError, ValueError, KeyError, TypeError):
        logging.exception("Application initialization failed")
        raise

