from .app import initialize
import sys
import logging
import threading
import subprocess
from src.network.server import handle_client, start_server


def main():
    try:
        initialize()
        server_thread, stop_event, server_lock, server_state = server_startup()
        try:
            while server_thread.is_alive():
                threading.Event().wait(1)  # Keep the main thread alive
        except KeyboardInterrupt:
            logging.info("KeyboardInterrupt received. Shutting down server.")
        finally:
            stop_server(stop_event, server_thread, server_lock, server_state)

            with server_lock:
                shutdown_action = server_state.get("shutdown_action")
                logging.info("Shutdown action received by main: %s", shutdown_action)

            if shutdown_action in ("restart", "shutdown"):
                command = "/r" if shutdown_action == "restart" else "/s"

                try:
                    subprocess.Popen(["shutdown", command, "/t", "5"], creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
                    logging.info("Windows %s requested", shutdown_action)
                except (subprocess.SubprocessError, OSError):
                    logging.exception("Failed to execute Windows power action")
    except Exception:
        logging.exception("An unexpected error occurred")
        return 1

def server_startup():
    startup_event, stop_event = threading.Event(), threading.Event()
    startup_error, server_state = {}, {}
    server_lock = threading.Lock()
    server_thread = threading.Thread(target=start_server, args=(startup_event, startup_error, stop_event, server_state, server_lock), daemon=False)

    server_thread.start()
    startup_event.wait()  # Wait for the server to signal that it has started

    if startup_error.get("exception"):
        logging.error("Server failed to start: %s", startup_error["exception"])
        raise startup_error["exception"]
    else:
        logging.info("Server started successfully.")
        return server_thread, stop_event, server_lock, server_state

def stop_server(stop_event, server_thread, server_lock, server_state):
    logging.info("Stopping server...")
    stop_event.set()  # Signal the server to stop
    
    logging.info("Shutdown: checking active client")
    with server_lock:
        if server_state.get("client"):
            logging.info("Shutdown: closing active client.")
            server_state["client"].close()  # Close the client socket if it exists
    logging.info("Shutdown: waiting for server thread.")
    server_thread.join()  # Wait for the server thread to finish

    logging.info("Shutdown: server thread joined.")

if __name__ == "__main__":
    sys.exit(main())