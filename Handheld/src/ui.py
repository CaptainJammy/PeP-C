import pygame
import queue
import logging
from src.network import worker
from src import touch
from src.screens.home import draw_home, handle_home_scroll, handle_home_mouse_down, handle_home_mouse_motion, handle_home_mouse_up, handle_home_press, handle_home_release, handle_home_swipe
from src.screens.telemetry import draw_telemetry, record_cpu_reading
from src.screens.controls import draw_controls, handle_playback_click, handle_volume_mouse_down, handle_volume_mouse_motion, handle_volume_mouse_up, clear_volume_preview, is_volume_waiting_for_update, reset_volume_waiting_for_update, handle_tab_click, handle_wol_click, handle_sleep_click, handle_restart_click, handle_shutdown_click, get_keyboard_key, handle_key_down, handle_key_up
from src.screens.pc_status import draw_pc_status, handle_pc_status_scroll, handle_pc_status_mouse_down, handle_pc_status_mouse_motion, handle_pc_status_mouse_up, handle_pc_status_press, handle_pc_status_swipe, handle_pc_status_release
from src.screens.settings import draw_settings, handle_settings_scroll, handle_settings_mouse_down, handle_settings_mouse_motion, handle_settings_mouse_up, handle_settings_press, handle_settings_swipe, handle_settings_release, handle_settings_switch, handle_settings_dropdown, is_settings_dropdown_open, handle_connection_dropdown, handle_autoreconnect_switch, handle_auto_start_switch, handle_home_screen_dropdown, handle_telemetry_refresh_dropdown, handle_keep_screen_awake_switch, handle_startup_delay_dropdown, handle_reset_settings, handle_exit
import src.screens.settings as settings_screen
from src.managers.display_manager import DisplayManager
from src.managers.settings_manager import load_settings

SCREENS = {
    "home": draw_home,
    "telemetry": draw_telemetry,
    "controls": draw_controls,
    "pc_status": draw_pc_status,
    "settings": draw_settings
}

def init_ui():
    pygame.init()

    screen = pygame.display.set_mode((1024, 600))##, pygame.FULLSCREEN)
    pygame.display.set_caption("PeP-C Handheld")

    return screen

def run_ui(config):
    # UI vars init
    screen = init_ui()
    clock = pygame.time.Clock()
    display_manager = DisplayManager()
    ignore_touch_release = False

    # Home screen vars init
    default_screen = load_settings().get("default_home_screen", "Home")
    current_screen = {
        "Home": "home",
        "Telemetry": "telemetry",
        "Controls": "controls",
        "PC Status": "pc_status",
        "Settings": "settings",
    }.get(default_screen, "home")
    selected_tab = 0

    # Telemetry vars init
    telemetry_data = worker.get_telemetry_status()
    connection_status = worker.get_connection_status()
    system_info = worker.get_system_info_status()

    # Media vars init
    volume = None
    media_state = {
        "playback": "Unavailable",
        "muted": None,
        "app_id": None,
        "app_name": None,
        "title": None,
        "artist": None,
        "album": None
    }

    # PC power vars init
    wol_message = None
    wol_message_time = None
    wol_alpha = 255
    sleep_confirmation = False
    sleep_confirmation_time = None
    sleep_success = None
    sleep_success_time = None
    restart_confirmation = False
    restart_confirmation_time = None
    restart_success = None
    restart_success_time = None
    shutdown_confirmation = False
    shutdown_confirmation_time = None
    shutdown_success = None
    shutdown_success_time = None

    # Keyboard vars init
    active_keyboard_key = None

    # Message queue emptying
    running = True

    while running:
        dt = clock.tick(30)
        while True:
            try:
                message = worker.telemetry_queue.get_nowait()
            except queue.Empty:
                break

            if message.get("type") == "telemetry_update":
                telemetry_data = message.get("payload", {})
                record_cpu_reading(telemetry_data)

        while True:
            try:
                message = worker.volume_queue.get_nowait()
            except queue.Empty:
                break

            volume = message.get("volume")

            if is_volume_waiting_for_update():
                clear_volume_preview()
                reset_volume_waiting_for_update()

        while True:
            try:
                message = worker.media_state_queue.get_nowait()
            except queue.Empty:
                break

            media_state.update(message)
            
        # Grab connection status and system info
        connection_status = worker.get_connection_status()
        system_info = worker.get_system_info_status()

        # Touchscreen event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEWHEEL:
                display_manager.reset_activity()
                if current_screen == "home":
                    handle_home_scroll(event)
                elif current_screen == "pc_status":
                    handle_pc_status_scroll(event)
                elif current_screen == "settings":
                    handle_settings_scroll(event)

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if not display_manager.display_on:
                    logging.info("Touch detected while display is off")
                    woke = display_manager.handle_activity(settings_screen.WAKE_ON_TOUCH)
                    logging.info("Display wake result: %s", woke)
                    ignore_touch_release = (event.button == 1)
                    continue
                display_manager.reset_activity()

                if current_screen != "home" and event.button == 1:
                    mouse_x, mouse_y = event.pos

                    if 24 <= mouse_x <= 136 and 24 <= mouse_y <= 72:
                        current_screen = "home"
                        continue
                    if current_screen =="controls" and event.button == 1:
                        tab = handle_tab_click(event.pos)

                        if tab is not None:
                            selected_tab = tab
                            logging.info("Selected controls tab: %s", selected_tab)
                            continue

                        if selected_tab == 0:
                            handle_playback_click(event.pos)
                            handle_volume_mouse_down(event.pos)

                        if selected_tab == 1:
                            power_result = handle_wol_click(event.pos, config)
                            if power_result is not None:
                                wol_message = power_result
                                wol_message_time = pygame.time.get_ticks() if wol_message else None
                            elif handle_sleep_click(event.pos):
                                if sleep_confirmation:
                                    sleep_success = worker.queue_command("sleep")
                                    sleep_confirmation = False
                                    sleep_confirmation_time = None
                                    sleep_success_time = pygame.time.get_ticks()
                                else:
                                    sleep_confirmation = True
                                    sleep_confirmation_time = pygame.time.get_ticks()
                            elif handle_restart_click(event.pos):
                                if restart_confirmation:
                                    restart_success = worker.queue_command("restart")
                                    restart_confirmation = False
                                    restart_confirmation_time = None
                                    restart_success_time = pygame.time.get_ticks()
                                else:
                                    restart_confirmation = True
                                    restart_confirmation_time = pygame.time.get_ticks()
                            elif handle_shutdown_click(event.pos):
                                if shutdown_confirmation:
                                    shutdown_success = worker.queue_command("shutdown")
                                    shutdown_confirmation = False
                                    shutdown_confirmation_time = None
                                    shutdown_success_time = pygame.time.get_ticks()
                                else:
                                    shutdown_confirmation = True
                                    shutdown_confirmation_time = pygame.time.get_ticks()

                        if selected_tab == 3 and connection_status.get("connected"):
                            key = get_keyboard_key(event.pos, keyboard_key_rects)

                            if key is not None:
                                active_keyboard_key = key
                                handle_key_down(key)

                
                if current_screen == "home":
                    handle_home_mouse_down(event)
                    handle_home_press(event)
                elif current_screen == "pc_status":
                    handle_pc_status_mouse_down(event)
                    handle_pc_status_press(event)
                elif current_screen == "settings":
                    if event.button == 1:
                            if handle_startup_delay_dropdown(event):
                                continue

                            if handle_connection_dropdown(event):
                                continue

                            if handle_settings_dropdown(event):
                                continue

                            if handle_home_screen_dropdown(event):
                                continue

                            if handle_telemetry_refresh_dropdown(event):
                                continue
                    if handle_keep_screen_awake_switch(event):
                        continue
                    
                    if handle_auto_start_switch(event):
                        continue
                    
                    if handle_autoreconnect_switch(event):
                        continue
                    
                    if handle_settings_switch(event):
                        continue

                    if handle_reset_settings(event):
                        continue

                    if handle_exit(event):
                        continue

                    handle_settings_mouse_down(event)
                    handle_settings_press(event)

            elif event.type == pygame.MOUSEMOTION:
                if current_screen == "home":
                    handle_home_mouse_motion(event)

                    if event.buttons[0]:
                        handle_home_swipe(event)
                elif current_screen == "controls":
                    handle_volume_mouse_motion(event.pos)
                elif current_screen == "pc_status":
                    handle_pc_status_mouse_motion(event)
                    handle_pc_status_swipe(event)
                elif current_screen == "settings":
                    handle_settings_mouse_motion(event)

                    if not is_settings_dropdown_open():
                        handle_settings_swipe(event)

            elif event.type == pygame.MOUSEBUTTONUP:
                if ignore_touch_release and event.button == 1:
                    ignore_touch_release = False
                    continue
                if event.button == 1 and active_keyboard_key is not None:
                    handle_key_up(active_keyboard_key)
                    active_keyboard_key = None
                    
                if current_screen == "home":
                    handle_home_mouse_up(event)
                    selected_app = handle_home_release(event)

                    if selected_app is not None:
                        current_screen = str(selected_app)
                elif current_screen == "controls" and event.button == 1:
                    handle_volume_mouse_up(event.pos)
                elif current_screen == "pc_status":
                    handle_pc_status_mouse_up(event)
                    handle_pc_status_release(event)
                elif current_screen == "settings":
                    handle_settings_mouse_up(event)
                    handle_settings_release(event)
                continue

        # Fade WOL message
        if wol_message is not None:
            elapsed = pygame.time.get_ticks() - wol_message_time

            if elapsed < 2000:
                wol_alpha = 255
            if elapsed >= 3000:
                wol_message = None
                wol_message_time = None
            elif elapsed >= 2000:
                wol_alpha = int(255 * (1 - (elapsed - 2000) / 1000))

        # Reset sleep confirmation message
        if sleep_confirmation_time is not None:
            elapsed = pygame.time.get_ticks() - sleep_confirmation_time

            if elapsed >= 5000:
                sleep_confirmation_time = None
                sleep_confirmation = False

        # Reset sleep success message
        if sleep_success_time is not None:
                    elapsed = pygame.time.get_ticks() - sleep_success_time
        
                    if elapsed >= 5000:
                        sleep_success_time = None
                        sleep_success = None

        # Reset restart confirmation message
        if restart_confirmation_time is not None:
            elapsed = pygame.time.get_ticks() - restart_confirmation_time

            if elapsed >= 5000:
                restart_confirmation_time = None
                restart_confirmation = False

        # Reset restart success message
        if restart_success_time is not None:
                    elapsed = pygame.time.get_ticks() - restart_success_time
        
                    if elapsed >= 5000:
                        restart_success_time = None
                        restart_success = None

        # Reset shutdown confirmation message
        if shutdown_confirmation_time is not None:
            elapsed = pygame.time.get_ticks() - shutdown_confirmation_time

            if elapsed >= 5000:
                shutdown_confirmation_time = None
                shutdown_confirmation = False

        # Reset shutdown success message
        if shutdown_success_time is not None:
                    elapsed = pygame.time.get_ticks() - shutdown_success_time
        
                    if elapsed >= 5000:
                        shutdown_success_time = None
                        shutdown_success = None
        display_manager.update(settings_screen.SCREEN_TIMEOUT, settings_screen.KEEP_SCREEN_AWAKE)
        if current_screen == "controls" and selected_tab == 2:
            touch.mouse_active.set()
        else:
            touch.mouse_active.clear()

        # UI rendering
        keyboard_key_rects = {}

        if current_screen == "telemetry":
            SCREENS[current_screen](screen, telemetry_data, connection_status)
        elif current_screen == "controls":
            keyboard_key_rects = SCREENS[current_screen](screen, connection_status, selected_tab, volume, media_state, config, wol_message, wol_alpha, sleep_confirmation, restart_confirmation, shutdown_confirmation, sleep_success, restart_success, shutdown_success)
        elif current_screen == "home":
            SCREENS[current_screen](screen, connection_status)
        elif current_screen == "pc_status":
            SCREENS[current_screen](screen, connection_status, system_info)
        elif current_screen == "settings":
            SCREENS[current_screen](screen, connection_status, dt)
        pygame.display.flip()

    pygame.quit()