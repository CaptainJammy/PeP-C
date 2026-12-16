import psutil
import json
import urllib.request

def get_cpu_temperature():
    url = "http://127.0.0.1:8085/data.json"

    try:
        with urllib.request.urlopen(url, timeout=2) as response:
            sensor_tree = json.loads(response.read().decode("utf-8"))
    except (OSError, ValueError):
        return None

    def find_sensor(node):
        if isinstance(node, dict):
            if (
                node.get("SensorId") == "/amdcpu/0/temperature/2"
                and node.get("Type") == "Temperature"
            ):
                value = node.get("Value")

                if isinstance(value, str):
                    try:
                        return float(value.replace("°C", "").strip())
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

def get_telemetry():
    cpu_dict = {
        "usage": psutil.cpu_percent(interval=None),
        "temperature": get_cpu_temperature()
    }

    memory = psutil.virtual_memory()
    memory_dict={
        "usage": memory.percent,
        "used": memory.used,
        "total": memory.total
    }

    gpu_dict={}

    storage_dict={}

    network_dict={}

    telemetry_data={
        "cpu": cpu_dict,
        "memory": memory_dict,
        "gpu": gpu_dict,
        "storage": storage_dict,
        "network": network_dict
    }
    return telemetry_data

if __name__ == "__main__":
    print("CPU Temperature:", get_cpu_temperature())
    