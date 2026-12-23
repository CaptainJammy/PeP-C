import pygame
import logging
from src.components.header import draw_header
from src.components.keyboard import KEYMAP, MODIFIER_KEYS, draw_keyboard as draw_keyboard_component
from src.assets import load_font, load_image
from src.network.worker import queue_command, queue_keyboard
from datetime import datetime
from src.network.wol import send_magic_packet

BACKGROUND = (10, 15, 61)

CARD_BACKGROUND = (22, 38, 83)
CARD_BORDER = (48, 69, 112)

TAB_BACKGROUND = (27, 55, 99)
TAB_BORDER = (54, 81, 121)

TAB_SELECTED = (21, 87, 116)
TAB_SELECTED_BORDER = (33, 195, 223)

SLIDER_TRACK = (52, 70, 106)
SLIDER_THUMB = (135, 152, 184)

WHITE = (241, 245, 255)
CYAN = (34, 211, 238)
MUTED = (170, 185, 220)
UNAVAILABLE = (111, 135, 179)

POWER_WAKE = TAB_SELECTED
POWER_WAKE_BORDER = TAB_SELECTED_BORDER

POWER_BUTTON = (32, 46, 80)
POWER_BUTTON_BORDER = CARD_BORDER

POWER_SHUTDOWN = (65, 39, 57)
POWER_SHUTDOWN_BORDER = (112, 63, 79)
POWER_SHUTDOWN_TEXT = (190, 135, 151)

POWER_INFO_BACKGROUND = (13, 27, 65)
POWER_INFO_BORDER = CARD_BORDER

volume_dragging = False
volume_preview = None
volume_waiting_for_update = False

playback_state = "Unavailable"
muted_state = None

pressed_keys = set()
latched_modifiers = set()
modifier_order = []
deferred_modifiers = set()
caps_lock_active = False ## This line was written by the handheld!
previous_keyboard_connection = False


def draw_tabs(screen, selected_tab):
    tabs = ["Media", "Power", "Mouse", "Keyboard"]

    tab_width = 232
    tab_height = 48
    tab_gap = 12
    tab_y = 100

    tab_font = load_font("Inter_18pt-SemiBold.ttf", 16)

    for i, tab in enumerate(tabs):
        x = 24 + i * (tab_width + tab_gap)

        tab_rect = pygame.Rect(x, tab_y, tab_width, tab_height)

        color = TAB_SELECTED if i == selected_tab else TAB_BACKGROUND

        pygame.draw.rect(screen, color, tab_rect, border_radius=10)

        pygame.draw.rect(screen, TAB_SELECTED_BORDER if i == selected_tab else TAB_BORDER, tab_rect, width=1, border_radius=10)

        text = tab_font.render(tab, True, WHITE)
        text_rect = text.get_rect(center=tab_rect.center)

        screen.blit(text, text_rect)

def handle_tab_click(position):
    x, y = position

    tab_width = 232
    tab_height = 48
    tab_gap = 12
    tab_y = 100

    if not tab_y <= y <= tab_y + tab_height:
        return None

    for i in range(4):
        tab_x = 24 + i * (tab_width + tab_gap)
        if tab_x <= x <= tab_x + tab_width:
            return i

    return None


def draw_maincard(screen):
    card_rect = pygame.Rect(24, 164, 976, 412)

    pygame.draw.rect(screen, CARD_BACKGROUND, card_rect, border_radius=14)
    pygame.draw.rect(screen, CARD_BORDER, card_rect, width=1, border_radius=14)

def draw_controls(screen, connection_status, selected_tab, volume, media_state, config, wol_message, wol_alpha, sleep_confirmation, restart_confirmation, shutdown_confirmation, sleep_success, restart_success, shutdown_success):
    screen.fill(BACKGROUND)

    draw_header(screen, connection_status, show_home_button=True)
    draw_tabs(screen, selected_tab)

    if selected_tab==0:
        draw_maincard(screen)
        draw_media(screen, media_state)
        draw_playback_controls(screen, media_state.get("playback") == "Playing", bool(media_state.get("muted")))
        draw_volume_controls(screen, volume)
        draw_connection_hint(screen, connection_status)
    elif selected_tab==1:
        draw_maincard(screen)
        draw_power(screen, connection_status, config, wol_message, wol_alpha, sleep_confirmation, restart_confirmation, shutdown_confirmation, sleep_success, restart_success, shutdown_success)
    elif selected_tab==2:
        draw_maincard(screen)
        draw_mouse(screen, connection_status, 255)
    elif selected_tab==3:
        return draw_keyboard(screen, connection_status)

## --------------------- MEDIA ---------------------

def draw_icon_button(screen, icon_path, x, y):
    icon = load_image(icon_path)
    if not (icon_path == "controls/mute.png" or icon_path == "controls/unmute.png"):
        icon = pygame.transform.smoothscale(icon, (45, 45))
    else:
        icon = pygame.transform.smoothscale(icon, (62, 62))

    screen.blit(icon, (x,y))

def draw_playback_controls(screen, is_playing, is_muted):
    play_icon = "controls/pause.png" if is_playing else "controls/play.png"
    mute_icon = "controls/mute.png" if is_muted else "controls/unmute.png"
    buttons = [
        ("controls/skipprev.png", 328, 391),
        (play_icon, 465, 391),
        ("controls/skipnext.png", 602, 391),
        (mute_icon, 856, 456)
    ]

    for icon_path, x, y in buttons:
        draw_icon_button(screen, icon_path, x, y)

def draw_volume_controls(screen, volume=None):
    label_font = load_font("Inter_18pt-Bold.ttf", 11)
    value_font = load_font("Inter_18pt-SemiBold.ttf", 15)

    screen.blit(label_font.render("VOLUME", True, MUTED), (56, 491))

    pygame.draw.rect(screen, SLIDER_TRACK, (156, 494, 600, 8), border_radius=4)

    displayed_volume = volume_preview if volume_preview is not None else volume

    if displayed_volume is not None:
        thumb_x = 156 + round(displayed_volume / 100 * 600)
        value_text = f"{displayed_volume}"
    else:
        thumb_x = 458
        value_text = "N/A"

    pygame.draw.circle(screen, SLIDER_THUMB, (thumb_x, 498), 12)

    screen.blit(value_font.render(value_text, True, MUTED), (780, 489))

def draw_connection_hint(screen, connection_status):
    hint_font = load_font("Inter_18pt-Regular.ttf", 12)

    if connection_status.get("connected"):
        hint = ""
    else:
        hint = "Connect to enable media controls"

    screen.blit(hint_font.render(hint, True, MUTED), (48, 533))

def draw_media(screen, media_state):
    title_font = load_font("Inter_18pt-Bold.ttf", 20)
    label_font = load_font("Inter_18pt-Bold.ttf", 11)
    value_font = load_font("Inter_18pt-SemiBold.ttf", 18)

    app_name = media_state.get("app_name") or "No active media"
    track_title = media_state.get("title") or "N/A"
    artist = media_state.get("artist")
    full_track_text = f"{track_title} - {artist}" if artist else track_title

    track_text = (full_track_text[:57] + "..." if len(full_track_text) > 60 else full_track_text)

    screen.blit(title_font.render("Media", True, WHITE), (48, 185))

    screen.blit(label_font.render("ACTIVE APPLICATION", True, MUTED), (48, 224))

    screen.blit(value_font.render(app_name, True, WHITE), (48, 244))

    screen.blit(label_font.render("TRACK", True, MUTED), (48, 287))

    screen.blit(value_font.render(track_text, True, WHITE), (48, 307))

    pygame.draw.line(screen, CARD_BORDER, (48, 349), (976, 349))

def handle_media_command(command):
    success = queue_command(command)

    if not success:
        logging.warning("Unable to send media command: PC disconnected")

def handle_playback_click(position):
    buttons = [
        (pygame.Rect(328, 391, 45, 45), "media_previous"),
        (pygame.Rect(465, 391, 45, 45), "media_play_pause"),
        (pygame.Rect(602, 391, 45, 45), "media_next"),
        (pygame.Rect(856, 456, 62, 62), "media_mute")
    ]

    for rect, command in buttons:
        if rect.collidepoint(position):
            handle_media_command(command)
            return

def get_volume_from_position(x):
    slider_start = 156
    slider_width = 600

    position = max(slider_start, min(x, slider_start + slider_width))

    volume = (position - slider_start) / slider_width * 100

    return round(volume)

def handle_volume_mouse_down(position):
    global volume_dragging, volume_preview

    x, y = position

    if 156 <= x <= 756 and 480 <= y <= 516:
        volume_dragging = True
        volume_preview = get_volume_from_position(x)

def handle_volume_mouse_motion(position):
    global volume_preview

    if not volume_dragging:
        return

    x, y = position
    volume_preview = get_volume_from_position(x)

def handle_volume_mouse_up(position):
    global volume_preview, volume_dragging, volume_waiting_for_update

    if not volume_dragging:
        return

    x, y = position
    volume_preview = get_volume_from_position(x)
    volume = volume_preview

    volume_dragging = False

    if volume is not None:
        volume_waiting_for_update = True
        success = queue_command("set_volume", {"volume": volume})

        if not success:
            logging.warning("Unable to set volume: PC disconnected")

def clear_volume_preview():
    global volume_preview
    volume_preview = None

def is_volume_waiting_for_update():
    return volume_waiting_for_update

def reset_volume_waiting_for_update():
    global volume_waiting_for_update
    volume_waiting_for_update = False

## --------------------- POWER ---------------------

def draw_power(screen, connection_status, config, wol_message, wol_alpha, sleep_confirmation, restart_confirmation, shutdown_confirmation, sleep_success, restart_success, shutdown_success):
    title_font = load_font("Inter_18pt-Bold.ttf", 20)
    label_font = load_font("Inter_18pt-Bold.ttf", 11)
    connected = connection_status.get("connected", False)

    if connected:
        status_text = "PC ONLINE"
        status_color = CYAN
    else:
        status_text = "PC OFFLINE"
        status_color = MUTED

    screen.blit(title_font.render("PC Power", True, WHITE), (56, 186))

    screen.blit(label_font.render(status_text, True, status_color), (56, 222))

    draw_power_buttons(screen, config, wol_message, wol_alpha, sleep_confirmation, restart_confirmation, connection_status, sleep_success, restart_success, shutdown_confirmation, shutdown_success)
    draw_power_info(screen, connection_status, config)

def draw_power_buttons(screen, config, wol_message, wol_alpha, sleep_confirmation, restart_confirmation, connection_status, sleep_success, restart_success, shutdown_confirmation, shutdown_success):

    wol_enabled = bool(config["pc"].get("mac_address"))

    sleep_message = "Sleep"
    if not connection_status.get("connected"):
        sleep_message = "Connect PC"
    elif sleep_confirmation:
        sleep_message = "Confirm Sleep?"
    if sleep_success:
        sleep_success = "PC slept"

    restart_message = "Restart"
    if not connection_status.get("connected"):
        restart_message = "Connect PC"
    elif restart_confirmation:
        restart_message = "Confirm Restart?"
    if restart_success:
        restart_message = "PC restarted"

    shutdown_message = "Shutdown"
    if not connection_status.get("connected"):
        shutdown_message = "Connect PC"
    elif shutdown_confirmation:
        shutdown_message = "Confirm Shutdown?"
    if shutdown_success:
        shutdown_message = "PC shutdown"

    buttons = [
        ("Wake PC" if wol_enabled else "Configure MAC address", POWER_WAKE if wol_enabled else POWER_BUTTON, POWER_WAKE_BORDER if wol_enabled else POWER_BUTTON_BORDER, WHITE if wol_enabled else MUTED),
        (sleep_message, POWER_BUTTON, POWER_BUTTON_BORDER, MUTED if connection_status.get("connected") else UNAVAILABLE),
        (restart_message, POWER_BUTTON, POWER_BUTTON_BORDER, MUTED if connection_status.get("connected") else UNAVAILABLE),
        (shutdown_message, POWER_SHUTDOWN if connection_status.get("connected") else POWER_BUTTON, POWER_SHUTDOWN_BORDER if connection_status.get("connected") else POWER_BUTTON_BORDER, POWER_SHUTDOWN_TEXT if connection_status.get("connected") else UNAVAILABLE)
    ]

    button_font = load_font("Inter_18pt-SemiBold.ttf", 16)

    for i, (label, color, border, text_color) in enumerate(buttons):
        x = 49 + i * 236
        y = 291

        button_rect = pygame.Rect(x, y, 220, 92)

        pygame.draw.rect(screen, color, button_rect, border_radius=10)

        pygame.draw.rect(screen, border, button_rect, width=1, border_radius=10)

        text = button_font.render(label, True, text_color)
        text_rect = text.get_rect(center=button_rect.center)

        screen.blit(text, text_rect)
    if wol_message is not None:
        wol_font = load_font("Inter_18pt-SemiBold.ttf", 12)
        wol_text = wol_font.render(wol_message, True, WHITE)
        wol_rect = wol_text.get_rect(center=(158.5, 395))
        wol_text.set_alpha(wol_alpha)

        screen.blit(wol_text, wol_rect)

def draw_power_info(screen, connection_status, config):
    panel_rect = pygame.Rect(48, 438, 928, 80)

    label_font = load_font("Inter_18pt-Bold.ttf", 11)
    value_font = load_font("Inter_18pt-SemiBold.ttf", 16)
    detail_font = load_font("Inter_18pt-Regular.ttf", 12)

    pygame.draw.rect(screen, POWER_INFO_BACKGROUND, panel_rect, border_radius=10)

    pygame.draw.rect(screen, POWER_INFO_BORDER, panel_rect, width=1, border_radius=10)

    last_connected = connection_status.get("last_connected")
    pc_name = connection_status.get("pc_name")
    mac_address = config["pc"].get("mac_address")

    if mac_address:
        wol_status = "Configured"
        wol_detail = mac_address
    else:
        wol_status = "Not configured"
        wol_detail = "MAC address not set"

    if last_connected:
        connected_text = datetime.fromtimestamp(last_connected).strftime("%b %d, %Y %I:%M %p")
        detail_text = f"Last connected to {pc_name}"
    else:
        connected_text = "No connection recorded"
        detail_text = "No previous connection to show"

    screen.blit(label_font.render("WAKE-ON-LAN", True, MUTED), (64, 450.5))
    screen.blit(value_font.render(wol_status, True, WHITE), (64, 467.5))
    screen.blit(detail_font.render(wol_detail, True, MUTED), (64, 490.5))

    screen.blit(label_font.render("LAST CONNECTED", True, MUTED), (544.5, 450.5))
    screen.blit(value_font.render(connected_text, True, WHITE), (544.5, 467.5))
    screen.blit(detail_font.render(detail_text, True, MUTED), (544.5, 490.5))

    pygame.draw.line(screen, CARD_BORDER, (511.5, 454), (511.5, 502))


def handle_wol_click(position, config):
    x, y = position

    wake_button = pygame.Rect(49, 291, 220, 92)

    if not wake_button.collidepoint(x, y):
        return None

    mac_address = config["pc"].get("mac_address")

    if not mac_address:
        logging.info("Detected WOL click, but no MAC address was configured")
        return "Unconfigured MAC address"

    try:
        send_magic_packet(mac_address)
        logging.info("Sent WOL magic packet")
        return "Packet sent"

    except OSError:
        logging.exception("WOL transmission failed")
        return "Transmission failed"

def handle_sleep_click(position):
    sleep_button = pygame.Rect(285, 291, 220, 92)

    return sleep_button.collidepoint(position)

def handle_restart_click(position):
    restart_button = pygame.Rect(521, 291, 220, 92)

    return restart_button.collidepoint(position)

def handle_shutdown_click(position):
    shutdown_button = pygame.Rect(757, 291, 220, 92)

    return shutdown_button.collidepoint(position)

## --------------------- MOUSE ---------------------

def draw_mouse(screen, connection_status, mouse_hint_alpha):
    trackpad = pygame.Rect(48, 221, 928, 340)

    pygame.draw.rect(screen, POWER_INFO_BACKGROUND, trackpad, border_radius=12)
    pygame.draw.rect(screen, POWER_INFO_BORDER, trackpad, border_radius=12, width=1)

    title_font = load_font("Inter_18pt-Bold.ttf", 20)
    mouse_hint_font = load_font("Inter_18pt-Medium.ttf", 16)
    connection_hint_font = load_font("Inter_18pt-Medium.ttf", 12)

    screen.blit(title_font.render("Touchpad", True, WHITE), (48, 182))

    mouse_hint_text = mouse_hint_font.render("Move pointer and left click with one finger", True, SLIDER_THUMB)
    mouse_hint_text.set_alpha(mouse_hint_alpha)
    screen.blit(mouse_hint_text, (351, 360))

    mouse_hint_text = mouse_hint_font.render("Scroll and right click with two fingers", True, SLIDER_THUMB)
    mouse_hint_text.set_alpha(mouse_hint_alpha)
    screen.blit(mouse_hint_text, (370, 387))

    if not connection_status.get("connected"):
        connection_hint_text = connection_hint_font.render("Connect to enable pointer control", True, MUTED)
        screen.blit(connection_hint_text, (720, 187))


## --------------------- KEYBOARD ---------------------
def draw_keyboard(screen, connection_status):
    global caps_lock_active, previous_keyboard_connection

    connected = connection_status.get("connected", False)

    if connected and not previous_keyboard_connection:
        caps_lock_active = False
        logging.info("Keyboard state synchronized: Caps Lock off")

    previous_keyboard_connection = connected

    hint_font = load_font("Inter_18pt-Regular.ttf", 12)

    if not connection_status.get("connected"):
        hint = "Connect to enable keyboard input"
        screen.blit(hint_font.render(hint, True, MUTED), (48, 552))

    keyboard_font = load_font("Inter_18pt-SemiBold.ttf", 12)

    shift_active = any(key in pressed_keys for key in ("left_shift", "right_shift"))
    keyboard_key_rects = draw_keyboard_component(screen, keyboard_font, pressed_keys, shift_active, caps_lock_active)

    return keyboard_key_rects

def handle_key_down(key):
    global caps_lock_active

    if key in pressed_keys:
        return

    pc_key = KEYMAP.get(key, key)

    if queue_keyboard("key_down", {"key": pc_key}):
        pressed_keys.add(key)

        if key == "caps_lock":
            caps_lock_active = not caps_lock_active
            logging.info("Caps Lock toggled: %s", caps_lock_active)

        if key in MODIFIER_KEYS and key not in modifier_order:
            modifier_order.append(key)

    logging.info("Keyboard state: pressed=%s, latched=%s", pressed_keys, latched_modifiers)

def handle_key_up(key):
    if key not in pressed_keys:
        return
    
    if key in MODIFIER_KEYS:
        pc_key = KEYMAP.get(key, key)

        if key in latched_modifiers:
            if modifier_order and key != modifier_order[0]:
                deferred_modifiers.add(key)
                logging.info("Deferred modifier release: %s", key)
                return

            if queue_keyboard("key_up", {"key": pc_key}):
                pressed_keys.remove(key)
                latched_modifiers.remove(key)
                modifier_order.remove(key)

                logging.info("Keyboard state after modifier release: pressed=%s, latched=%s, order=%s", pressed_keys, latched_modifiers, modifier_order)

                while modifier_order and modifier_order[0] in deferred_modifiers:
                    deferred_key = modifier_order[0]
                    deferred_pc_key = KEYMAP.get(deferred_key, deferred_key)

                    if not queue_keyboard("key_up", {"key": deferred_pc_key}):
                        break

                    pressed_keys.remove(deferred_key)
                    latched_modifiers.remove(deferred_key)
                    deferred_modifiers.remove(deferred_key)
                    modifier_order.remove(deferred_key)

                    logging.info("Released deferred modifier: %s", deferred_key)
        else:
            latched_modifiers.add(key)
        logging.info("Keyboard state after modifier release: pressed=%s, latched=%s, order=%s", pressed_keys, latched_modifiers, modifier_order)

        return

    pc_key = KEYMAP.get(key, key)

    if queue_keyboard("key_up", {"key": pc_key}):
        pressed_keys.remove(key)
        logging.info("Keyboard state after key release: pressed=%s, latched=%s, order=%s", pressed_keys, latched_modifiers, modifier_order)

def get_keyboard_key(position, key_rects):
    for key, rect in key_rects.items():
        if rect.collidepoint(position):
            return key

    return None
