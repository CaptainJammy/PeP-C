import pygame
from src.screens.home import draw_home


def init_ui():
    pygame.init()

    screen = pygame.display.set_mode((1024, 600))
    pygame.display.set_caption("PeP-C Handheld")

    return screen

def run_ui():
    screen = init_ui()
    clock = pygame.time.Clock()

    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        draw_home(screen)
        pygame.display.flip()
        clock.tick(30)

    pygame.quit()

run_ui()