import pygame

from src.components.header import draw_header
from src.components.launcher_state import LauncherState
from src.assets import load_font

BACKGROUND = (10, 15, 61)
WHITE = (241, 245, 255)
CYAN = (34, 211, 238)
MUTED = (170, 185, 220)

CARD_BACKGROUND = (22, 38, 83)
CARD_BORDER = (48, 69, 112)

SCREEN_WIDTH = 1024

# Scrolling
VIEWPORT_TOP = 110
VIEWPORT_BOTTOM = 480
VIEWPORT_HEIGHT = VIEWPORT_BOTTOM - VIEWPORT_TOP

SCROLLBAR_WIDTH = 8
SCROLLBAR_RIGHT_MARGIN = 24

SCROLL_TRACK_COLOR = (17, 27, 74)
SCROLL_THUMB_COLOR = (38, 54, 111)

SCROLL_SPEED = 30
DRAG_THRESHOLD = 8

PC_STATUS_STATE = LauncherState()

CARD_X = 32
CARD_WIDTH = 936
CARD_HEIGHT = 150
CARD_GAP = 20

CARD_RADIUS = 12

SECTION_TITLE_X = 56
SECTION_TITLE_OFFSET_Y = 20

def get_card_rect(index, state):
    y = VIEWPORT_TOP + CARD_GAP + index * (CARD_HEIGHT + CARD_GAP)
    y -= state.scroll_offset

    return pygame.Rect(CARD_X, y, CARD_WIDTH, CARD_HEIGHT)

def draw_status_card(screen, rect, title):
    pygame.draw.rect(screen, CARD_BACKGROUND, rect, border_radius=CARD_RADIUS)

    pygame.draw.rect(screen, CARD_BORDER, rect, width=1, border_radius=CARD_RADIUS)

    title_font = load_font("Inter_18pt-Bold.ttf", 18)

    title_surface = title_font.render(title, True, WHITE)

    screen.blit(title_surface, (rect.x + SECTION_TITLE_X - CARD_X, rect.y + SECTION_TITLE_OFFSET_Y))

def calculate_content_height():
    return (CARD_GAP + 3 * CARD_HEIGHT + 3 * CARD_GAP)

def draw_pc_status(screen, connection_status):
    screen.fill(BACKGROUND)

    content_height = calculate_content_height()
    PC_STATUS_STATE.update_max_scroll(content_height, VIEWPORT_HEIGHT)

    draw_header(screen, connection_status, show_home_button=True)

    old_clip = screen.get_clip()

    viewport = pygame.Rect(24, VIEWPORT_TOP, SCREEN_WIDTH - SCROLLBAR_RIGHT_MARGIN - SCROLLBAR_WIDTH - 32, VIEWPORT_HEIGHT)

    screen.set_clip(viewport)

    sections = ["Connection", "System Information", "PeP-C Companion"]

    for index, title in enumerate(sections):
        rect = get_card_rect(index, PC_STATUS_STATE)
        draw_status_card(screen, rect, title)

    screen.set_clip(old_clip)