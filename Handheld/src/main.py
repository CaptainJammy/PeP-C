import sys
import logging
import threading

from src.app import initialize
from src.ui import run_ui
from src.network import worker
from src import touch
from src.managers.connection_manager import get_active_connection


def main():
    network_thread = None

    try:
        config = initialize()

        touch_device = touch.initialize_touch()
        touch_thread = None

        if touch_device is not None:
            touch_thread = threading.Thread(
                target=touch.read_touch_events,
                args=(touch_device,),
                daemon=True
            )

            touch_thread.start()

        active_connection = get_active_connection()

        if active_connection is None:
            raise RuntimeError("No active PC configuration is configured")

        
        host = active_connection["host"]
        port = active_connection["port"]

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

        touch.touch_stop_event.set()

        if touch_thread is not None:
            touch_thread.join(timeout=2)
            if touch_thread.is_alive():
                logging.warning("Touch reader did not stop within timeout")

        if touch_device is not None:
            touch_device.close()

    return 0

if __name__ == "__main__":
    sys.exit(main())