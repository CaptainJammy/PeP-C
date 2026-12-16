import pygame
import queue
from src.network import worker
from src.screens.home import draw_home, handle_home_scroll, handle_home_mouse_down, handle_home_mouse_motion, handle_home_mouse_up, handle_home_press, handle_home_release, handle_home_swipe
from src.screens.telemetry import draw_telemetry, record_cpu_reading

SCREENS = {
    "home": draw_home,
    "telemetry": draw_telemetry,
}

def init_ui():
    pygame.init()

    screen = pygame.display.set_mode((1024, 600))
    pygame.display.set_caption("PeP-C Handheld")

    return screen

def run_ui():
    screen = init_ui()
    clock = pygame.time.Clock()
    current_screen = "telemetry"

    telemetry_data = worker.get_telemetry_status()
    connection_status = worker.get_connection_status()

    running = True

    while running:
        while True:
            try:
                message = worker.message_queue.get_nowait()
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
                handle_home_mouse_down(event)
                handle_home_press(event)

            elif event.type == pygame.MOUSEMOTION:
                handle_home_mouse_motion(event)

                if event.buttons[0]:
                    handle_home_swipe(event)

            elif event.type == pygame.MOUSEBUTTONUP:
                handle_home_mouse_up(event)
                selected_app = handle_home_release(event)

                if selected_app is not None:
                    print(f"Nav request to {selected_app}")
        if current_screen == "telemetry":
            SCREENS[current_screen](screen, telemetry_data, connection_status)
        else:
            SCREENS[current_screen](screen, connection_status)
        pygame.display.flip()
        clock.tick(30)

    pygame.quit()