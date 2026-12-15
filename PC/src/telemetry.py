import psutil

def get_telemetry():
    cpu_dict = {
        "usage": psutil.cpu_percent(interval=None),
        "temperature": None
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