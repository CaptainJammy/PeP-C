import json
import logging
from pathlib import Path
from datetime import datetime

def load_config():
    config_path = Path(__file__).resolve().parent.parent / "config" / "config.json"

    default_config = {
        "app_name": "PeP-C Companion",
        "log_level": "INFO",
        "max_log_entries": 10000
    }

    if not config_path.exists():
        config_path.parent.mkdir(parents=True, exist_ok=True)

        with config_path.open("w", encoding="utf-8") as file:
            json.dump(default_config, file, indent=4)

        return default_config

    with config_path.open("r", encoding="utf-8") as file:
        return json.load(file)

class RetentionFileHandler(logging.FileHandler):
    RECORD_SEPARATOR = b"\x1e\n"

    def migrate_existing_log(self, filename):
        path = Path(filename)

        if not path.exists() or path.stat().st_size == 0:
            return

        with path.open("rb") as file:
            contents = file.read()

        if self.RECORD_SEPARATOR not in contents:
            timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
            archive_path = path.with_name(f"app-previous-{timestamp}.log")
            path.rename(archive_path)

    def __init__(self, filename, max_entries):
        self.max_entries = max_entries

        self.entries_since_prune = 0

        self.migrate_existing_log(filename)

        super().__init__(filename, mode="ab", encoding=None)
        self.prune_logs()

    def emit(self, record):
        try:
            message = self.format(record).encode("utf-8")
            self.stream.write(message + self.RECORD_SEPARATOR)
            self.flush()

            self.entries_since_prune += 1

            if self.entries_since_prune >= 100:
                self.prune_logs()
                self.entries_since_prune = 0
        except Exception:
            self.handleError(record)

    def prune_logs(self):
        self.stream.flush()

        with open(self.baseFilename, "rb") as file:
            entries = file.read().split(self.RECORD_SEPARATOR)

        entries = [entry for entry in entries if entry]

        if len(entries) > self.max_entries:
            entries = entries[-self.max_entries:]

            self.stream.close()

            try:
                with open(self.baseFilename, "wb") as file:
                    file.write(self.RECORD_SEPARATOR.join(entries))
                    file.write(self.RECORD_SEPARATOR)

            finally:
                self.stream = self._open()

def setup_logging(level=logging.INFO, max_log_entries=10000):
    log_path = Path(__file__).resolve().parent.parent / "logs" / "app.log"

    if not log_path.parent.exists():
        log_path.parent.mkdir(parents=True, exist_ok=True)

    file_handler = RetentionFileHandler(log_path, max_log_entries)

    console_handler = logging.StreamHandler()

    formatter = logging.Formatter(
       "%(asctime)s | %(levelname)s | %(message)s"
    )
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)

    logging.basicConfig(
        level=level,
        handlers=[file_handler, console_handler],
        force=True
    )

def initialize():
    try:
        config = load_config()
        if not isinstance(config, dict):
            raise ValueError("Configuration must be set to a JSON object.")
        if not isinstance(config.get("app_name"), str):
            raise ValueError("'app_name' must be a string.")
        log_level = config.get("log_level", "INFO")

        if not isinstance(log_level, str):
            raise ValueError("'log_level' must be a string.")

        level = getattr(logging, log_level.upper(), None)

        valid_levels = [logging.DEBUG, logging.INFO, logging.WARNING, logging.ERROR, logging.CRITICAL]

        if level not in valid_levels:
            raise ValueError(f"Invalid log level: {config.get('log_level')}")

        max_log_entries = config.get("max_log_entries", 10000)

        if isinstance(max_log_entries, bool) or not isinstance(max_log_entries, int) or max_log_entries <= 0:
            raise ValueError("'max_log_entries' must be a positive integer.")

        setup_logging(level, max_log_entries)
        logging.info("%s initialized successfully", config["app_name"])

    except (OSError, json.JSONDecodeError, ValueError, KeyError, TypeError):
        logging.exception("Application initialization failed")
        raise

def benchmark_logging(entry_count):
    import time

    logger = logging.getLogger("retention_benchmark")
    logger.setLevel(logging.INFO)

    start = time.perf_counter()

    for i in range(entry_count):
        logger.info("Benchmark log entry %d", i + 1)

    elapsed = time.perf_counter() - start

    print(f"\nBenchmark: {entry_count:,} entries")
    print(f"Elapsed: {elapsed:.3f} seconds")
    print(f"Average: {elapsed / entry_count * 1000:.3f} ms per entry")

