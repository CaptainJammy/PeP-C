import psutil
import json
import time
import urllib.request
import threading
import copy
import logging

previous_network_stats = None
previous_network_time = None

telemetry_lock = threading.Lock()
telemetry_stop_event = threading.Event()

telemetry_cache = {
    "cpu": {
        "usage": None,
        "temperature": None
    },
    "memory": {
        "usage": None,
        "used": None,
        "total": None
    },
    "gpu": {
        "usage": None,
        "temperature": None,
        "vram_used": None,
        "vram_total": None
    },
    "storage": {
        "C": {
            "used": None,
            "total": None,
            "usage": None
        },
        "D": {
                "used": None,
                "total": None,
                "usage": None
            }
    },
    "network": {}
}


def get_lhm_sensors(sensor_ids):
    url = "http://127.0.0.1:8085/data.json"

    try:
        with urllib.request.urlopen(url, timeout=2) as response:
            sensor_tree = json.loads(response.read().decode("utf-8"))
    except (OSError, ValueError):
        return {}

    sensors = {}


    def find_sensors(node):
        if isinstance(node, dict):
            sensor_id = node.get("SensorId")
            
            if sensor_id in sensor_ids:
                value = node.get("Value")

                if isinstance(value, str):
                    try:
                        sensors[sensor_id] = float(
                            value.replace("°C", "")
                            .replace("%", "")
                            .replace("MB", "")
                            .strip()
                        )
                    except ValueError:
                        sensors[sensor_id] = None

            for child in node.get("Children", []):
                find_sensors(child)

        elif isinstance(node, list):
            for item in node:
                find_sensors(item)

    find_sensors(sensor_tree)
    return sensors

def get_network_speeds():
    global previous_network_stats, previous_network_time

    current_stats = psutil.net_io_counters()
    current_time = time.monotonic()

    if previous_network_stats is None:
        previous_network_stats = current_stats
        previous_network_time = current_time
        return {
            "download": None,
            "upload": None
        }

    elapsed = current_time - previous_network_time

    if elapsed <= 0:
        return {
            "download": None,
            "upload": None
        }

    download = (current_stats.bytes_recv - previous_network_stats.bytes_recv) * 8 / elapsed / 1000000
    upload = (current_stats.bytes_sent - previous_network_stats.bytes_sent) * 8 / elapsed / 1000000

    previous_network_stats = current_stats
    previous_network_time = current_time

    return {
        "download": download,
        "upload": upload
    }

def get_telemetry():
    sensor_ids = [
        "/amdcpu/0/temperature/2",
        "/gpu-nvidia/0/load/0",
        "/gpu-nvidia/0/temperature/0",
        "/gpu-nvidia/0/smalldata/1",
        "/gpu-nvidia/0/smalldata/2"
    ]

    sensors = get_lhm_sensors(sensor_ids)

    cpu_dict = {
        "usage": psutil.cpu_percent(interval=None),
        "temperature": sensors.get("/amdcpu/0/temperature/2")
    }

    memory = psutil.virtual_memory()
    memory_dict={
        "usage": memory.percent,
        "used": memory.used,
        "total": memory.total
    }

    gpu_dict={
        "usage": sensors.get("/gpu-nvidia/0/load/0"),
        "temperature": sensors.get("/gpu-nvidia/0/temperature/0"),
        "vram_used": sensors.get("/gpu-nvidia/0/smalldata/1"),
        "vram_total": sensors.get("/gpu-nvidia/0/smalldata/2")
    }

    storage_dict={}
    for drive in ("C:\\", "D:\\"):
        try:
            usage = psutil.disk_usage(drive)

            storage_dict[drive[0]] = {
                "used": usage.used,
                "total": usage.total,
                "usage": usage.percent
            }

        except OSError:
            storage_dict[drive[0]] = {
                "used": None,
                "total": None,
                "usage": None
            }

    network_dict = get_network_speeds()

    telemetry_data={
        "cpu": cpu_dict,
        "memory": memory_dict,
        "gpu": gpu_dict,
        "storage": storage_dict,
        "network": network_dict
    }
    return telemetry_data

def update_telemetry_cache():
    global telemetry_cache

    try:
        telemetry_data = get_telemetry()

        with telemetry_lock:
            telemetry_cache = telemetry_data

        return True

    except Exception:
        logging.exception("Telemetry collection failed")
        return False

def get_cached_telemetry():
    with telemetry_lock:
        return copy.deepcopy(telemetry_cache)

def telemetry_worker():
    logging.info("Telemetry worker started")

    while not telemetry_stop_event.is_set():
        update_telemetry_cache()

        telemetry_stop_event.wait(5)

    logging.info("Telemetry worker stopped")