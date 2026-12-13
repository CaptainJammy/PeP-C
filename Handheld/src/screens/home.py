import pygame
from src.assets import load_image
from src.components.app_tile import draw_app_tile
from src.app_registry import APPS
from src.components.launcher_state import LauncherState

BACKGROUND = (10, 15, 61)
WHITE = (241, 245, 255)
CYAN = (34, 211, 238)
MUTED = (170, 185, 220)
STATUSCOLOR = {
    "disconnected": (248, 113, 113),
    "connected": (52, 211, 153),
    "connecting": (251, 191, 36)
}

SCREEN_WIDTH = 1024

GRID_COLUMNS = 4
ICON_WIDTH = 112

GRID_START_X = 95
GRID_START_Y = 118

GRID_COLUMN_GAP = (SCREEN_WIDTH - 2 * (GRID_START_X) - (GRID_COLUMNS * ICON_WIDTH)) // (GRID_COLUMNS - 1)
GRID_ROW_GAP = 82

## Scrolling constants

VIEWPORT_TOP = 110
VIEWPORT_BOTTOM = 480
VIEWPORT_HEIGHT = VIEWPORT_BOTTOM - VIEWPORT_TOP

SCROLLBAR_WIDTH = 8
SCROLLBAR_RIGHT_MARGIN = 24

SCROLL_TRACK_COLOR = (17, 27, 74)
SCROLL_THUMB_COLOR = (38, 54, 111)

SCROLL_SPEED = 30 # Configurable later via settings page
DRAG_THRESHOLD = 8

LAUNCHER_STATE = LauncherState()

def draw_launcher(screen, state):
    old_clip = screen.get_clip()

    viewport = pygame.Rect(
        24,
        VIEWPORT_TOP,
        SCREEN_WIDTH - SCROLLBAR_RIGHT_MARGIN - SCROLLBAR_WIDTH - 32,
        VIEWPORT_HEIGHT
    )

    screen.set_clip(viewport)

    for index, app in enumerate(APPS):
        row = index // GRID_COLUMNS
        column = index % GRID_COLUMNS

        x = GRID_START_X + column * (ICON_WIDTH + GRID_COLUMN_GAP)
        y = GRID_START_Y + row * (ICON_WIDTH + GRID_ROW_GAP)

        y -= state.scroll_offset

        draw_app_tile(screen, app, x, y)

    screen.set_clip(old_clip)


def draw_header(screen):
    logo = load_image("icons/logo.png")
    
    title_font = pygame.font.Font("assets/fonts/Inter_18pt-Bold.ttf", 23)
    subtitle_font = pygame.font.Font("assets/fonts/Inter_18pt-Bold.ttf", 10)
    status_font = pygame.font.Font("assets/fonts/Inter_18pt-Regular.ttf", 13)

    logo = pygame.transform.smoothscale(logo, (40, 40))
    screen.blit(logo, (32, 25))

    title = title_font.render("PeP-C", True, WHITE)
    subtitle = subtitle_font.render("PERSONAL PC COMPANION", True, MUTED)

    screen.blit(title, (84, 25))
    screen.blit(subtitle, (84, 54))

    pc_text = status_font.render( "PC · Not configured", True, WHITE)
    screen.blit(pc_text, (824, 25))

    pygame.draw.circle(screen, (239, 68, 68), (830, 53), 5)
    status_text = status_font.render("Disconnected", True, STATUSCOLOR["disconnected"])
    screen.blit(status_text, (845, 45))

    pygame.draw.line(
        screen,
        (48, 29, 112),
        (24, 90),
        (1000, 90),
        1
    )

def calculate_content_height():
    app_count = len(APPS)

    rows = (app_count + GRID_COLUMNS - 1) // GRID_COLUMNS

    if rows == 0:
        return 0

    return rows * ICON_WIDTH + (rows - 1) * GRID_ROW_GAP

def calculate_scrollbar(state, content_height):
    if state.max_scroll <= 0:
        return None

    thumb_height = max(30, int(VIEWPORT_HEIGHT * VIEWPORT_HEIGHT / content_height))

    track_height = VIEWPORT_HEIGHT - thumb_height

    thumb_y = VIEWPORT_TOP + (state.scroll_offset / state.max_scroll) * track_height

    scrollbar_x = SCREEN_WIDTH - SCROLLBAR_RIGHT_MARGIN - SCROLLBAR_WIDTH

    return pygame.Rect(
        scrollbar_x,
        int(thumb_y),
        SCROLLBAR_WIDTH,
        thumb_height
    )

def draw_scrollbar(screen, state, content_height):
    thumb_rect = calculate_scrollbar(state, content_height)

    if thumb_rect is None:
        return

    track_rect = pygame.Rect(
        thumb_rect.x,
        VIEWPORT_TOP,
        SCROLLBAR_WIDTH,
        VIEWPORT_HEIGHT,
    )

    pygame.draw.rect(
        screen,
        SCROLL_TRACK_COLOR,
        track_rect,
        border_radius=4
    )

    pygame.draw.rect(
        screen,
        SCROLL_THUMB_COLOR,
        thumb_rect,
        border_radius=4
    )
    
def draw_home(screen):
    screen.fill(BACKGROUND)

    content_height = calculate_content_height()

    LAUNCHER_STATE.update_max_scroll(content_height, VIEWPORT_HEIGHT)

    draw_header(screen)
    draw_launcher(screen, LAUNCHER_STATE)
    draw_scrollbar(screen, LAUNCHER_STATE, content_height)
