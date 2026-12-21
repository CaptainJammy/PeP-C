import socket
import logging
import json
import threading
import subprocess
from .connection import parse_message, process_message
from ..telemetry import telemetry_worker, telemetry_stop_event
from ..controls.media import start_media_state_monitor, start_media_state_reader

host_target = '0.0.0.0'
host_port = 8765

def process(line, client_socket, client_address):
    decoded_line = line.decode("utf-8")
    logging.info("Processing line from %s: %s", client_address, decoded_line)
    message = parse_message(decoded_line)
    logging.info("Parsed message: %s", message)

    if message is None:
        return

    response = process_message(message)
    logging.info("Generated response: %s", response)

    response_json = json.dumps(response) + "\n"
    response_bytes = response_json.encode("utf-8")
    client_socket.sendall(response_bytes)

    logging.info("Sent %s response to %s.", response["type"], client_address)

    return response["payload"].get("shutdown_action")

def handle_client(client_socket, client_address, stop_event, server_state, server_lock):
    try:
        # Receive data from the client
        buffer = bytearray()
        while True:
            data = client_socket.recv(1024)
            if not data:
                if buffer:
                    logging.warning("Discarding incomplete data from %s.", client_address)
                break
    
    
            buffer.extend(data)
            # Find the end of the line in the buffer
            end_index = buffer.find(b'\n')
    
            # Process each complete line in the buffer if there is a new line character and it fits within the length constraints
            while end_index != -1:
                line = buffer[:end_index]
                
                if len(line) > 64 * 1024:   # 64 KB, configurable later
                    logging.warning("Received line exceeds maximum length from %s. Closing connection.", client_address)
                    raise ValueError("Line exceeds maximum length.")
                elif len(line) == 0:
                    logging.warning("Received empty line from %s. Discarding line.", client_address)
                else:
                    #If no errors, process the line
                    shutdown_action = process(line, client_socket, client_address)

                    if shutdown_action:
                        with server_lock:
                            server_state["shutdown_action"] = shutdown_action

                        stop_event.set()
                        return
                del buffer[:end_index + 1]

                #Update the end_index for the next iteration
                end_index = buffer.find(b'\n')
    
    
            if len(buffer) > 64 * 1024:   # 64 KB, configurable later
                logging.warning("Buffer exceeds maximum length from %s. Closing connection.", client_address)
                raise ValueError("Buffer exceeds maximum length.")
    
    except UnicodeDecodeError:
        logging.error("Received data from %s could not be decoded. Closing connection.", client_address)

    except ValueError as ve:
        logging.error("Error processing data from %s: %s", client_address, ve)

    except OSError as e:
        if stop_event.is_set():
            logging.info("Server is shutting down. Closing connection from %s.", client_address)
        else:
            logging.error("OSError occurred while handling client %s: %s", client_address, e)
       
    finally:
        client_socket.close()
        logging.info("Connection from %s has been closed.", client_address)

def start_server(startup_event, startup_error, stop_event, server_state, server_lock):
    server_socket = None
    telemetry_thread = None
    media_state_thread = None
    try:
        try: #Startup phase
            server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            server_socket.bind((host_target, host_port))
            server_socket.listen(5)
            server_socket.settimeout(0.5)  # Set a timeout for the accept call to allow periodic checks for stop_event
            startup_event.set()  # Signal that the server has started successfully

            telemetry_stop_event.clear()

            telemetry_thread = threading.Thread(
                target=telemetry_worker,
                name="TelemetryWorker",
                daemon=True
            )

            telemetry_thread.start()

            start_media_state_monitor()

            media_state_thread = start_media_state_reader()

        except Exception as e:
            logging.exception("Error starting server: %s", e)
            startup_error["exception"] = e
            startup_event.set()  # Signal that the server failed to start
            return
        try: #Main operation phase
            logging.info("Server is listening on %s:%d", host_target, host_port)
            while not stop_event.is_set():
                try:
                    # Establish a connection with the client
                    client_socket, client_address = server_socket.accept()
                    logging.info("Connection from %s has been established.", client_address)
                    with server_lock:
                        server_state["client"] = client_socket
                    try:
                        handle_client(client_socket, client_address, stop_event, server_state, server_lock)
                    except Exception:
                        logging.exception("Error handling client %s", client_address)
                    finally:
                        with server_lock:
                            server_state.pop("client", None)  # Remove client from state after handling
                except socket.timeout:
                    continue  # Continue to check for stop_event
        finally:
            logging.info("Server is shutting down.")
    finally:
        from ..controls import media

        if media.powershell_process is not None:
            try:
                if media.powershell_process.poll() is None:
                    media.powershell_process.terminate()

                media.powershell_process.wait(timeout=5)
                logging.info("Media state monitor stopped")
            except (subprocess.TimeoutExpired, OSError):
                logging.exception("Media state monitor cleanup failed")

        if media_state_thread is not None:
            media_state_thread.join(timeout=5)

            if media_state_thread.is_alive():
                logging.warning("Media state reader did not stop cleanly")
            else:
                logging.info("Media state reader stopped")
        
        telemetry_stop_event.set()

        if telemetry_thread is not None:
            telemetry_thread.join(timeout=10)

        if server_socket is not None:
            server_socket.close()
            logging.info("Server has been shut down.")
