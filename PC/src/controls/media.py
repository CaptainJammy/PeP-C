import ctypes
import time
import logging
from pycaw.pycaw import AudioUtilities
import subprocess
from pathlib import Path
import threading
import json

VK_MEDIA_PLAY_PAUSE = 0xB3
VK_MEDIA_PREV_TRACK = 0xB1
VK_MEDIA_NEXT_TRACK = 0xB0
VK_VOLUME_MUTE = 0xAD

SCRIPT_PATH = Path(__file__).with_name("media_state.ps1")

powershell_process = None
media_state = {
    "playback": "Unavailable",
    "app_id": None,
    "app_name": None,
    "title": None,
    "artist": None,
    "album": None
}

def send_media_key(keycode):
    KEYEVENTF_KEYUP = 0x0002

    ctypes.windll.user32.keybd_event(keycode, 0, 0, 0)
    ctypes.windll.user32.keybd_event(keycode, 0, KEYEVENTF_KEYUP, 0)

def play_pause(payload):
    send_media_key(VK_MEDIA_PLAY_PAUSE)
    return {}

def previous_track(payload):
    send_media_key(VK_MEDIA_PREV_TRACK)
    return {}

def next_track(payload):
    send_media_key(VK_MEDIA_NEXT_TRACK)
    return {}

def mute(payload):
    send_media_key(VK_VOLUME_MUTE)
    return {}

def get_volume():
    devices = AudioUtilities.GetSpeakers()
    volume_control = devices.EndpointVolume

    volume = volume_control.GetMasterVolumeLevelScalar()
    return round(volume*100)

def get_mute_state():
    devices = AudioUtilities.GetSpeakers()
    volume_control = devices.EndpointVolume

    return volume_control.GetMute()

def set_volume(payload):
    volume = payload.get("volume")

    if isinstance(volume, bool) or not isinstance(volume, int):
        raise ValueError("Volume must be an integer")

    if not 0<= volume <= 100:
        raise ValueError("Volume must be between 0 and 100")

    devices = AudioUtilities.GetSpeakers()
    volume_control = devices.EndpointVolume

    volume_control.SetMasterVolumeLevelScalar(volume / 100, None)

    return {}

def start_media_state_monitor():
    global powershell_process

    powershell_process = subprocess.Popen(
        [
            "powershell.exe",
            "-NoProfile",
            "-ExecutionPolicy", "Bypass",
            "-File", str(SCRIPT_PATH)
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
        bufsize=1
    )

    logging.info("Media state monitor started")

def read_media_state():
    global media_state

    while powershell_process and powershell_process.poll() is None:
        output = powershell_process.stdout.readline()

        if not output:
            continue

        try:
            state = json.loads(output.strip())

            if isinstance(state, dict):
                media_state.update(state)

        except json.JSONDecodeError:
            logging.warning("Invalid media state JSON recieved")

def start_media_state_reader():
    reader_thread = threading.Thread(
        target=read_media_state,
        daemon=True
    )
    reader_thread.start()
    return reader_thread