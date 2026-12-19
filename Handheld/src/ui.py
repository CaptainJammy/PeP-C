import pygame
import queue
from src.network import worker
from src.screens.home import draw_home, handle_home_scroll, handle_home_mouse_down, handle_home_mouse_motion, handle_home_mouse_up, handle_home_press, handle_home_release, handle_home_swipe
from src.screens.telemetry import draw_telemetry, record_cpu_reading
from src.screens.controls import draw_controls, handle_playback_click


SCREENS = {
    "home": draw_home,
    "telemetry": draw_telemetry,
    "controls": draw_controls
}

def init_ui():
    pygame.init()

    screen = pygame.display.set_mode((1024, 600))
    pygame.display.set_caption("PeP-C Handheld")

    return screen

def run_ui():
    screen = init_ui()
    clock = pygame.time.Clock()
    current_screen = "home"

    telemetry_data = worker.get_telemetry_status()
    connection_status = worker.get_connection_status()

    running = True

    while running:
        while True:
            try:
                message = worker.telemetry_queue.get_nowait()
            except queue.Empty:
                break

            if message.get("type") == "telemetry_update":
                telemetry_data = message.get("payload", {})
                record_cpu_reading(telemetry_data)

        connection_status = worker.get_connection_status()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEWHEEL:
                handle_home_scroll(event)

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if current_screen != "home" and event.button == 1:
                    mouse_x, mouse_y = event.pos

                    if 24 <= mouse_x <= 136 and 24 <= mouse_y <= 72:
                        current_screen = "home"
                        continue
                    if current_screen =="controls" and event.button == 1:
                        handle_playback_click(event.pos)
                
                if current_screen == "home":
                    handle_home_mouse_down(event)
                    handle_home_press(event)

            elif event.type == pygame.MOUSEMOTION:
                handle_home_mouse_motion(event)

                if event.buttons[0]:
                    handle_home_swipe(event)

            elif event.type == pygame.MOUSEBUTTONUP:
                if current_screen == "home":
                    handle_home_mouse_up(event)
                    selected_app = handle_home_release(event)

                    if selected_app is not None:
                        current_screen = str(selected_app)
                continue
        if current_screen == "telemetry":
            SCREENS[current_screen](screen, telemetry_data, connection_status)
        elif current_screen == "controls":
            SCREENS[current_screen](screen, connection_status, 0)
        else:
            SCREENS[current_screen](screen, connection_status)
        pygame.display.flip()
        clock.tick(30)

    pygame.quit()