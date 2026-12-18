import pygame
from src.components.header import draw_header
from src.assets import load_font

BACKGROUND = (10, 15, 61)

CARD_BACKGROUND = (22, 38, 83)
CARD_BORDER = (48, 69, 112)

TAB_BACKGROUND = (27, 55, 99)
TAB_BORDER = (54, 81, 121)

TAB_SELECTED = (21, 87, 116)
TAB_SELECTED_BORDER = (33, 195, 223)

WHITE = (241, 245, 255)
CYAN = (34, 211, 238)
MUTED = (170, 185, 220)

def draw_controls(screen, connection_status):
    screen.fill(BACKGROUND)

    draw_header(screen, connection_status, show_home_button=True)

    tabs = ["Media", "Power", "Mouse", "Keyboard"]

    tab_width = 232
    tab_height = 48
    tab_gap = 12
    tab_y = 100

    selected_tab = 0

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

    card_rect = pygame.Rect(24, 164, 976, 412)

    pygame.draw.rect(screen,CARD_BACKGROUND,card_rect,border_radius=14)

    pygame.draw.rect(screen, CARD_BORDER, card_rect, width=1, border_radius=14)