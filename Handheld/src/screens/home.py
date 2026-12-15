import pygame
from src.assets import load_image
from src.components.app_tile import draw_app_tile, get_app_tile_rect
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

LABEL_HEIGHT = 18
LABEL_OFFSET = 16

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

    return rows * (ICON_WIDTH + LABEL_HEIGHT + LABEL_OFFSET) + (rows - 1) * GRID_ROW_GAP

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

def handle_home_scroll(event):
    LAUNCHER_STATE.scroll_offset -= event.y * SCROLL_SPEED

    LAUNCHER_STATE.scroll_offset = max(0, min(LAUNCHER_STATE.scroll_offset, LAUNCHER_STATE.max_scroll))

def handle_home_mouse_down(event):
    thumb_rect = calculate_scrollbar(LAUNCHER_STATE, calculate_content_height())

    if thumb_rect is None:
        return
    
    mouse_position = event.pos

    if thumb_rect.collidepoint(mouse_position):
        LAUNCHER_STATE.dragging_thumb = True

        LAUNCHER_STATE.thumb_drag_offset = (mouse_position[1] - thumb_rect.y)

def handle_home_mouse_motion(event):
    if not LAUNCHER_STATE.dragging_thumb:
        return

    content_height = calculate_content_height()
    thumb_rect = calculate_scrollbar(LAUNCHER_STATE, content_height)

    if thumb_rect is None:
        return

    track_height = VIEWPORT_HEIGHT - thumb_rect.height
    new_thumb_y = event.pos[1] - LAUNCHER_STATE.thumb_drag_offset

    new_thumb_y = max(VIEWPORT_TOP, min(new_thumb_y, VIEWPORT_BOTTOM - thumb_rect.height))

    scroll_ratio = (new_thumb_y - VIEWPORT_TOP) / track_height

    LAUNCHER_STATE.scroll_offset = (scroll_ratio * LAUNCHER_STATE.max_scroll)

def handle_home_mouse_up(event):
    if event.button == 1:
        LAUNCHER_STATE.dragging_thumb = False

def handle_home_press(event):
    if LAUNCHER_STATE.dragging_thumb:
        return

    viewport = pygame.Rect(
        24,
        VIEWPORT_TOP,
        SCREEN_WIDTH - SCROLLBAR_RIGHT_MARGIN - SCROLLBAR_WIDTH -32,
        VIEWPORT_HEIGHT
    )

    if viewport.collidepoint(event.pos):
        LAUNCHER_STATE.press_position = event.pos
        LAUNCHER_STATE.last_pointer_y = event.pos[1]
        LAUNCHER_STATE.swiping = False

def handle_home_swipe(event):
    if LAUNCHER_STATE.press_position is None:
        return

    if LAUNCHER_STATE.dragging_thumb:
        return

    current_y = event.pos[1]
    start_y = LAUNCHER_STATE.press_position[1]

    if not LAUNCHER_STATE.swiping:
        if abs(current_y - start_y) < DRAG_THRESHOLD:
            return

        LAUNCHER_STATE.swiping = True

    delta_y = current_y - LAUNCHER_STATE.last_pointer_y

    LAUNCHER_STATE.scroll_offset -= delta_y

    LAUNCHER_STATE.scroll_offset = max(0, min(LAUNCHER_STATE.scroll_offset, LAUNCHER_STATE.max_scroll))

    LAUNCHER_STATE.last_pointer_y = current_y

def handle_home_release(event):
    if event.button != 1:
        return

    app_id = None


    if not LAUNCHER_STATE.swiping and LAUNCHER_STATE.press_position is not None:
        app_id = get_clicked_app(LAUNCHER_STATE.press_position, LAUNCHER_STATE)
    
    LAUNCHER_STATE.press_position = None
    LAUNCHER_STATE.last_pointer_y = None
    LAUNCHER_STATE.swiping = False

    return app_id

def get_clicked_app(click_pos, state):
    for index, app in enumerate(APPS):
        row = index // GRID_COLUMNS
        column = index % GRID_COLUMNS

        x = GRID_START_X + column * (ICON_WIDTH + GRID_COLUMN_GAP)
        y = GRID_START_Y + row * (ICON_WIDTH + GRID_ROW_GAP)

        y -= state.scroll_offset

        tile_rect = get_app_tile_rect(x, y)

        if tile_rect.collidepoint(click_pos):
            return app["id"]

    return None