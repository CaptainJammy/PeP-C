import psutil
import json
import time
import urllib.request

previous_network_stats = None
previous_network_time = None


def get_lhm_sensor(sensor_id):
    url = "http://127.0.0.1:8085/data.json"

    try:
        with urllib.request.urlopen(url, timeout=2) as response:
            sensor_tree = json.loads(response.read().decode("utf-8"))
    except (OSError, ValueError):
        return None

    def find_sensor(node):
        if isinstance(node, dict):
            if (node.get("SensorId") == sensor_id):
                value = node.get("Value")

                if isinstance(value, str):
                    try:
                        return float(
                            value.replace("°C", "")
                            .replace("%", "")
                            .replace("MB", "")
                            .strip())
                    
                    except ValueError:
                        return None

            for child in node.get("Children", []):
                result = find_sensor(child)
                if result is not None:
                    return result

        elif isinstance(node, list):
            for item in node:
                result = find_sensor(item)
                if result is not None:
                    return result

        return None

    return find_sensor(sensor_tree)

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
    cpu_dict = {
        "usage": psutil.cpu_percent(interval=None),
        "temperature": get_lhm_sensor("/amdcpu/0/temperature/2")
    }

    memory = psutil.virtual_memory()
    memory_dict={
        "usage": memory.percent,
        "used": memory.used,
        "total": memory.total
    }

    gpu_dict={
        "usage": get_lhm_sensor("/gpu-nvidia/0/load/0"),
        "temperature": get_lhm_sensor("/gpu-nvidia/0/temperature/0"),
        "vram_used": get_lhm_sensor("/gpu-nvidia/0/smalldata/1"),
        "vram_total": get_lhm_sensor("/gpu-nvidia/0/smalldata/2")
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
    print("Storage:", storage_dict)
    return telemetry_data
    