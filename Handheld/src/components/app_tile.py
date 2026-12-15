import pygame
from src.assets import load_image, load_font

ICON_SIZE = (112, 112)

def get_app_tile_rect(x, y):
    return pygame.Rect(x, y, ICON_SIZE[0], ICON_SIZE[1])

WHITE = (241, 245, 255)

def draw_app_tile(screen, app, x, y):
    icon = load_image(app["icon"])
    icon = pygame.transform.smoothscale(icon, ICON_SIZE)

    screen.blit(icon, (x, y))

    label_font = load_font("Inter_18pt-Medium.ttf", 14)
    label = label_font.render(app["name"], True, WHITE)

    label_x = x + (ICON_SIZE[0] - label.get_width())//2
    label_y = y + ICON_SIZE[1] + 16

    screen.blit(label, (label_x, label_y))