import ctypes
import time
import logging

VK_MEDIA_PLAY_PAUSE = 0xB3
VK_MEDIA_PREV_TRACK = 0xB1
VK_MEDIA_NEXT_TRACK = 0xB0
VK_VOLUME_MUTE = 0xAD


def send_media_key(keycode):
    start = time.perf_counter()

    KEYEVENTF_KEYUP = 0x0002

    ctypes.windll.user32.keybd_event(keycode, 0, 0, 0)
    ctypes.windll.user32.keybd_event(keycode, 0, KEYEVENTF_KEYUP, 0)

    logging.info("Media key execution: %s.6f seconds", time.perf_counter() - start)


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