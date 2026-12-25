import platform
import winreg
import subprocess
from src.version import VERSION

def get_cpu_name():
    try:
        key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0", 0, winreg.KEY_READ)

        value, _ = winreg.QueryValueEx(key, "ProcessorNameString")
        winreg.CloseKey(key)

        return value.strip()
    except OSError:
        return platform.processor()

def get_windows_name():
    try:
        key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows NT\CurrentVersion")

        product_name, _ = winreg.QueryValueEx(key, "ProductName")
        display_version, _ = winreg.QueryValueEx(key, "DisplayVersion")
        winreg.CloseKey(key)

        release = platform.release()

        if release == "11":
            product_name = product_name.replace("Windows 10", "Windows 11")

        return f"{product_name} ({display_version})"
    except OSError:
        return f"{platform.system()} {platform.release()}"

def get_gpu_name():
    try:
        result = subprocess.run(
            ["powershell", "-NoProfile", "-Command", "Get-CimInstance Win32_VideoController | Select-Object -ExpandProperty Name"],
            capture_output=True,
            text=True,
            timeout=10,
            check=True
        )

        names = [
            name.strip()
            for name in result.stdout.splitlines()
            if name.strip()
        ]


        for name in names:
            if "NVIDIA" in name:
                return name
        
        return names[0] if names else "Unknown"

    except (subprocess.SubprocessError, OSError):
        return "Unknown"

def get_system_info():
    return {
        "os": get_windows_name(),
        "os_version": platform.version(),
        "architecture": platform.architecture()[0],
        "processor": get_cpu_name(),
        "gpu": get_gpu_name(),
        "machine": platform.machine(),
        "version": VERSION,
    }