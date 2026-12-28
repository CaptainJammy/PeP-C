import pygame

from src.components.header import draw_header
from src.components.launcher_state import LauncherState
from src.components.switch import SwitchAnimation, draw_switch, handle_switch_event, TRACK_WIDTH
from src.components.dropdown import draw_dropdown, handle_dropdown_event, OPTION_HEIGHT
from src.assets import load_font

from src.managers.connection_manager import load_connections, set_active_connection
from src.network.worker import connection_queue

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

SETTINGS_STATE = LauncherState()

WAKE_ON_TOUCH = True
WAKE_ON_TOUCH_ANIMATION = SwitchAnimation(WAKE_ON_TOUCH)

SCREEN_TIMEOUT_OPTIONS = [
    "Never", 
    "1 minute", 
    "5 minutes", 
    "10 minutes", 
    "15 minutes"
]
SCREEN_TIMEOUT = "5 minutes"
SCREEN_TIMEOUT_OPEN = False

def is_settings_dropdown_open():
    return SCREEN_TIMEOUT_OPEN or CONNECTION_OPEN

CONNECTIONS = load_connections()
ACTIVE_CONNECTION = CONNECTIONS["active_connection"]
CONNECTION_OPTIONS = [connection["pc_name"] for connection in CONNECTIONS["connections"]]
CONNECTION_OPEN = False

CARD_X = 32
CARD_WIDTH = 936
CARD_HEIGHT = 190
CARD_GAP = 20

CARD_RADIUS = 12

SECTION_TITLE_X = 56
SECTION_TITLE_OFFSET_Y = 20

ROW_PADDING = 32

def get_card_rect(index, state):
    y = VIEWPORT_TOP + CARD_GAP + index * (CARD_HEIGHT + CARD_GAP)
    y -= state.scroll_offset

    return pygame.Rect(CARD_X, y, CARD_WIDTH, CARD_HEIGHT)

def draw_settings_card(screen, rect, title):
    pygame.draw.rect(screen, CARD_BACKGROUND, rect, border_radius=CARD_RADIUS)

    pygame.draw.rect(screen, CARD_BORDER, rect, width=1, border_radius=CARD_RADIUS)

    title_font = load_font("Inter_18pt-Bold.ttf", 18)

    title_surface = title_font.render(title, True, WHITE)

    screen.blit(title_surface, (rect.x + SECTION_TITLE_X - CARD_X, rect.y + SECTION_TITLE_OFFSET_Y))

def draw_setting_row(screen, rect, label, animation):
    label_font = load_font("Inter_18pt-Regular.ttf", 16)

    label_surface = label_font.render(label, True, WHITE)

    label_y = rect.y + 78

    screen.blit(label_surface, (rect.x + 24, label_y))

    switch_x = rect.right - ROW_PADDING - TRACK_WIDTH
    switch_y = rect.y + 68

    draw_switch(screen, switch_x, switch_y, animation)

def get_wake_switch_rect(card_rect):
    return pygame.Rect(card_rect.right - 80, card_rect.y + 68, 52, 30)

def get_timeout_dropdown_rect(card_rect):
    return pygame.Rect(card_rect.right - 240, card_rect.y + 118, 200, 42)

def get_connection_dropdown_rect(card_rect):
    return pygame.Rect(card_rect.right - 240, card_rect.y + 68, 200, 42)

def calculate_content_height():
    return (CARD_GAP + 3 * CARD_HEIGHT + 3 * CARD_GAP)

def calculate_scrollbar(state, content_height):
    if state.max_scroll <= 0:
        return None

    thumb_height = max(30, int(VIEWPORT_HEIGHT * VIEWPORT_HEIGHT / content_height))

    track_height = VIEWPORT_HEIGHT - thumb_height

    thumb_y = VIEWPORT_TOP + (state.scroll_offset / state.max_scroll) * track_height

    scrollbar_x = SCREEN_WIDTH - SCROLLBAR_RIGHT_MARGIN - SCROLLBAR_WIDTH

    return pygame.Rect(scrollbar_x, int(thumb_y), SCROLLBAR_WIDTH, thumb_height)

def draw_scrollbar(screen, state, content_height):
    thumb_rect = calculate_scrollbar(state, content_height)

    if thumb_rect is None:
        return

    track_rect = pygame.Rect(thumb_rect.x, VIEWPORT_TOP, SCROLLBAR_WIDTH, VIEWPORT_HEIGHT)

    pygame.draw.rect(screen, SCROLL_TRACK_COLOR, track_rect, border_radius=int(SCROLLBAR_WIDTH/2))

    pygame.draw.rect(screen, SCROLL_THUMB_COLOR, thumb_rect, border_radius=int(SCROLLBAR_WIDTH/2))

def handle_settings_scroll(event):
    global SCREEN_TIMEOUT_OPEN
    SCREEN_TIMEOUT_OPEN = False

    SETTINGS_STATE.scroll_offset -= event.y * SCROLL_SPEED

    SETTINGS_STATE.scroll_offset = max(0, min(SETTINGS_STATE.scroll_offset, SETTINGS_STATE.max_scroll))

def handle_settings_mouse_down(event):
    thumb_rect = calculate_scrollbar(SETTINGS_STATE, calculate_content_height())

    if thumb_rect is None:
        return
    
    mouse_position = event.pos

    if thumb_rect.collidepoint(mouse_position):
        SETTINGS_STATE.dragging_thumb = True

        SETTINGS_STATE.thumb_drag_offset = (mouse_position[1] - thumb_rect.y)

def handle_settings_mouse_motion(event):
    if not SETTINGS_STATE.dragging_thumb:
        return

    content_height = calculate_content_height()
    thumb_rect = calculate_scrollbar(SETTINGS_STATE, content_height)

    if thumb_rect is None:
        return

    track_height = VIEWPORT_HEIGHT - thumb_rect.height
    new_thumb_y = event.pos[1] - SETTINGS_STATE.thumb_drag_offset

    new_thumb_y = max(VIEWPORT_TOP, min(new_thumb_y, VIEWPORT_BOTTOM - thumb_rect.height))

    scroll_ratio = (new_thumb_y - VIEWPORT_TOP) / track_height

    SETTINGS_STATE.scroll_offset = (scroll_ratio * SETTINGS_STATE.max_scroll)

def handle_settings_mouse_up(event):
    if event.button == 1:
        SETTINGS_STATE.dragging_thumb = False

def handle_settings_press(event):
    if SETTINGS_STATE.dragging_thumb:
        return

    viewport = pygame.Rect(
        24,
        VIEWPORT_TOP,
        SCREEN_WIDTH - SCROLLBAR_RIGHT_MARGIN - SCROLLBAR_WIDTH -32,
        VIEWPORT_HEIGHT
    )

    if viewport.collidepoint(event.pos):
        SETTINGS_STATE.press_position = event.pos
        SETTINGS_STATE.last_pointer_y = event.pos[1]
        SETTINGS_STATE.swiping = False

def handle_settings_swipe(event):
    if SETTINGS_STATE.press_position is None:
        return

    if SETTINGS_STATE.dragging_thumb:
        return

    current_y = event.pos[1]
    start_y = SETTINGS_STATE.press_position[1]

    if not SETTINGS_STATE.swiping:
        if abs(current_y - start_y) < DRAG_THRESHOLD:
            return

        SETTINGS_STATE.swiping = True

    delta_y = current_y - SETTINGS_STATE.last_pointer_y

    SETTINGS_STATE.scroll_offset -= delta_y

    SETTINGS_STATE.scroll_offset = max(0, min(SETTINGS_STATE.scroll_offset, SETTINGS_STATE.max_scroll))

    SETTINGS_STATE.last_pointer_y = current_y

def handle_settings_release(event):
    if event.button != 1:
        return
    
    SETTINGS_STATE.press_position = None
    SETTINGS_STATE.last_pointer_y = None
    SETTINGS_STATE.swiping = False

def handle_settings_switch(event):
    global WAKE_ON_TOUCH

    display_card = get_card_rect(0, SETTINGS_STATE)
    switch_rect = get_wake_switch_rect(display_card)

    WAKE_ON_TOUCH, clicked = handle_switch_event(event, switch_rect, WAKE_ON_TOUCH)

    if clicked:
        WAKE_ON_TOUCH_ANIMATION.animate_to(WAKE_ON_TOUCH)
        return True

    return False

def handle_settings_dropdown(event):
    global SCREEN_TIMEOUT, SCREEN_TIMEOUT_OPEN

    dropdown_rect = get_timeout_dropdown_rect(get_card_rect(0, SETTINGS_STATE))

    menu_rect = pygame.Rect(dropdown_rect.x, dropdown_rect.bottom + 4, dropdown_rect.width, len(SCREEN_TIMEOUT_OPTIONS) * OPTION_HEIGHT)

    clicked_dropdown = (dropdown_rect.collidepoint(event.pos) or (SCREEN_TIMEOUT_OPEN and menu_rect.collidepoint(event.pos)))

    was_open = SCREEN_TIMEOUT_OPEN

    SCREEN_TIMEOUT, SCREEN_TIMEOUT_OPEN, changed = handle_dropdown_event(event, dropdown_rect, SCREEN_TIMEOUT_OPTIONS, SCREEN_TIMEOUT, SCREEN_TIMEOUT_OPEN)

    return clicked_dropdown or was_open != SCREEN_TIMEOUT_OPEN

def handle_connection_dropdown(event):
    global ACTIVE_CONNECTION, CONNECTION_OPEN, CONNECTIONS, CONNECTION_OPTIONS

    dropdown_rect = get_connection_dropdown_rect(get_card_rect(1, SETTINGS_STATE))

    menu_rect = pygame.Rect(dropdown_rect.x, dropdown_rect.bottom + 4, dropdown_rect.width, len(CONNECTION_OPTIONS) * OPTION_HEIGHT)

    clicked_dropdown = (dropdown_rect.collidepoint(event.pos) or (SCREEN_TIMEOUT_OPEN and menu_rect.collidepoint(event.pos)))

    was_open = CONNECTION_OPEN

    selected, CONNECTION_OPEN, changed = handle_dropdown_event(event, dropdown_rect, CONNECTION_OPTIONS, ACTIVE_CONNECTION, CONNECTION_OPEN)

    if changed:
        connection = next((item for item in CONNECTIONS["connections"] if item["pc_name"] == selected), None)

        if connection and set_active_connection(selected):
            ACTIVE_CONNECTION = selected
            connection_queue.put(connection)
            CONNECTIONS = load_connections()
        else:
            CONNECTION_OPTIONS = False

    return clicked_dropdown or was_open != CONNECTION_OPEN



def draw_settings(screen, connection_status, dt):
    screen.fill(BACKGROUND)
    WAKE_ON_TOUCH_ANIMATION.update(dt)

    content_height = calculate_content_height()
    SETTINGS_STATE.update_max_scroll(content_height, VIEWPORT_HEIGHT)

    draw_header(screen, connection_status, show_home_button=True)

    old_clip = screen.get_clip()

    viewport = pygame.Rect(24, VIEWPORT_TOP, SCREEN_WIDTH - SCROLLBAR_RIGHT_MARGIN - SCROLLBAR_WIDTH - 32, VIEWPORT_HEIGHT)
    screen.set_clip(viewport)

    sections = ["Display", "Network", "Application"]

    for index, title in enumerate(sections): #Card drawing
        rect = get_card_rect(index, SETTINGS_STATE)
        draw_settings_card(screen, rect, title)

    for index, title in enumerate(sections): #Settings drawing
        rect = get_card_rect(index, SETTINGS_STATE)
        if title == "Display":
                draw_setting_row(screen, rect, "Wake on Touch", WAKE_ON_TOUCH_ANIMATION)

                label_font = load_font("Inter_18pt-Regular.ttf", 16)
                label_surface = label_font.render("Screen Timeout", True, WHITE)

                screen.blit(label_surface, (rect.x + 24, rect.y + 130))

                draw_dropdown(screen, get_timeout_dropdown_rect(rect), SCREEN_TIMEOUT, SCREEN_TIMEOUT_OPTIONS, SCREEN_TIMEOUT_OPEN)
        if title == "Network":
            label_font = load_font("Inter_18pt-Regular.ttf", 16)
            label_surface = label_font.render("PC Connection", True, WHITE)

            screen.blit(label_surface, (rect.x + 24, rect.y + 78))

            draw_dropdown(screen, get_connection_dropdown_rect(rect), ACTIVE_CONNECTION or "No Connection", CONNECTION_OPTIONS, CONNECTION_OPEN)

    screen.set_clip(old_clip)

    draw_scrollbar(screen, SETTINGS_STATE, content_height)