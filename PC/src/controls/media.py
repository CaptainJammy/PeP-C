import ctypes
import time
import logging
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
from comtypes import CLSCTX_ALL

VK_MEDIA_PLAY_PAUSE = 0xB3
VK_MEDIA_PREV_TRACK = 0xB1
VK_MEDIA_NEXT_TRACK = 0xB0
VK_VOLUME_MUTE = 0xAD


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