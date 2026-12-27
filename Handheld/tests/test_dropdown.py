import pygame

from src.components.dropdown import draw_dropdown, draw_dropdown_options, handle_dropdown_event

pygame.init()

SCREEN_WIDTH = 600
SCREEN_HEIGHT = 400

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Dropdown Test")

clock = pygame.time.Clock()
running = True

options = ["Never", "1 minute", "5 minutes", "10 minutes", "15 minutes"]
selected = "5 minutes"
is_open = False

dropdown_rect = pygame.Rect(100, 150, 240, 42)

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        selected, is_open, changed = handle_dropdown_event(event, dropdown_rect, options, selected, is_open)

    screen.fill((10, 15, 61))

    draw_dropdown(screen, dropdown_rect, selected, options, is_open)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()