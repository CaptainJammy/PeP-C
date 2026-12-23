import sys
import logging
import threading

from src.app import initialize
from src.ui import run_ui
from src.network import worker
from src import touch


def main():
    network_thread = None

    try:
        config = initialize()

        touch_device = touch.initialize_touch()
        print(touch_device)

        host = config["pc"]["host"]
        port = config["pc"]["port"]

        network_thread = threading.Thread(
            target = worker.network_worker,
            args = (host, port),
            daemon = True
        )

        network_thread.start()

        run_ui(config)

    except KeyboardInterrupt:
        logging.info("Application shutting down")

    except Exception:
        logging.exception("Application encountered an unexpected error.")
        return 1

    finally:
        worker.shutdown_event.set()

        if network_thread is not None:
            network_thread.join(timeout=7)

            if network_thread.is_alive():
                logging.warning("Network worker did not stop within timeout.")

    return 0

if __name__ == "__main__":
    sys.exit(main())