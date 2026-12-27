import pygame

from src.assets import load_font

BACKGROUND = (10, 15, 61)
WHITE = (241, 245, 255)
CYAN = (34, 211, 238)
MUTED = (170, 185, 220)

CARD_BACKGROUND = (22, 38, 83)
CARD_BORDER = (48, 69, 112)

DROPDOWN_HEIGHT = 42
OPTION_HEIGHT = 40
DROPDOWN_RADIUS = 8

def draw_dropdown(screen, rect, selected, options, is_open=False):
    pygame.draw.rect(screen, CARD_BACKGROUND, rect, border_radius=DROPDOWN_RADIUS)

    pygame.draw.rect(screen, CARD_BORDER, rect, width=1, border_radius=DROPDOWN_RADIUS)

    font = load_font("Inter_18pt-Regular.ttf", 15)

    text_surface = font.render(selected, True, WHITE)
    text_rect = text_surface.get_rect(midleft=(rect.x + 14, rect.centery))
    screen.blit(text_surface, text_rect)

    arrow_points = (
        [
            (rect.right - 17, rect.centery + 3),
            (rect.right - 13, rect.centery - 3),
            (rect.right - 9, rect.centery + 3)
        ]
        if not is_open else
        [
            (rect.right - 17, rect.centery - 3),
            (rect.right - 13, rect.centery + 3),
            (rect.right - 9, rect.centery - 3),
        ]
    )
    pygame.draw.lines(screen, MUTED, False, arrow_points, 2)

    if is_open:
        draw_dropdown_options(screen, rect, options, selected)

def draw_dropdown_options(screen, rect, options, selected):
    font = load_font("Inter_18pt-Regular.ttf", 15)

    menu_rect = pygame.Rect(rect.x, rect.bottom + 4, rect.width, len(options) * OPTION_HEIGHT)

    pygame.draw.rect(screen, CARD_BACKGROUND, menu_rect, border_radius=DROPDOWN_RADIUS)

    pygame.draw.rect(screen, CARD_BORDER, menu_rect, width=1, border_radius=DROPDOWN_RADIUS)

    for index, option in enumerate(options):
        option_rect = pygame.Rect(rect.x, menu_rect.y + index * OPTION_HEIGHT, rect.width, OPTION_HEIGHT)

        if option == selected:
            highlight_rect = option_rect.inflate(-8, -6)

            pygame.draw.rect(screen, (32, 55, 100), highlight_rect, border_radius=6)

            check_font = load_font("Inter_18pt-Bold.ttf", 16)
            check_surface = check_font.render("✓", True, CYAN)
            check_rect = check_surface.get_rect(midright=(option_rect.right - 14, option_rect.centery))
            screen.blit(check_surface, check_rect)

        color = CYAN if option == selected else WHITE

        text_surface = font.render(option, True, color)
        text_rect = text_surface.get_rect(midleft=(option_rect.x + 14, option_rect.centery))

        screen.blit(text_surface, text_rect)


def handle_dropdown_event(event, rect, options, selected, is_open):
    if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
        return selected, is_open, False

    if rect.collidepoint(event.pos):
        return selected, not is_open, False

    if is_open:
        for index, option in enumerate(options):
            option_rect = pygame.Rect(rect.x, rect.bottom + 4 + index * OPTION_HEIGHT, rect.width, OPTION_HEIGHT)

            if option_rect.collidepoint(event.pos):
                return option, False, True

        return selected, False, False

    return selected, is_open, False