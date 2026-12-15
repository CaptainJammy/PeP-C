import pygame
from src.screens.home import draw_home, handle_home_scroll, handle_home_mouse_down, handle_home_mouse_motion, handle_home_mouse_up, handle_home_press, handle_home_release, handle_home_swipe

SCREENS = {
    "home": draw_home,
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

    running = True

    while running:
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

        SCREENS[current_screen](screen)
        pygame.display.flip()
        clock.tick(30)

    pygame.quit()

run_ui()