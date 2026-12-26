import pygame
from datetime import datetime

from src.components.header import draw_header
from src.components.launcher_state import LauncherState
from src.assets import load_font
from src.network.worker import get_system_info_status
from src.version import VERSION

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

def draw_pc_status(screen, connection_status, system_info):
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

        if index == 0:
            draw_connection_details(screen, rect, connection_status)
        elif index == 1:
            draw_system_info(screen, rect, system_info)
        elif index == 2:
            draw_companion_details(screen, rect, system_info)

    screen.set_clip(old_clip)

    draw_scrollbar(screen, PC_STATUS_STATE, content_height)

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

def handle_pc_status_scroll(event):
    PC_STATUS_STATE.scroll_offset -= event.y * SCROLL_SPEED

    PC_STATUS_STATE.scroll_offset = max(0, min(PC_STATUS_STATE.scroll_offset, PC_STATUS_STATE.max_scroll))

def handle_pc_status_mouse_down(event):
    thumb_rect = calculate_scrollbar(PC_STATUS_STATE, calculate_content_height())

    if thumb_rect is None:
        return
    
    mouse_position = event.pos

    if thumb_rect.collidepoint(mouse_position):
        PC_STATUS_STATE.dragging_thumb = True

        PC_STATUS_STATE.thumb_drag_offset = (mouse_position[1] - thumb_rect.y)

def handle_pc_status_mouse_motion(event):
    if not PC_STATUS_STATE.dragging_thumb:
        return

    content_height = calculate_content_height()
    thumb_rect = calculate_scrollbar(PC_STATUS_STATE, content_height)

    if thumb_rect is None:
        return

    track_height = VIEWPORT_HEIGHT - thumb_rect.height
    new_thumb_y = event.pos[1] - PC_STATUS_STATE.thumb_drag_offset

    new_thumb_y = max(VIEWPORT_TOP, min(new_thumb_y, VIEWPORT_BOTTOM - thumb_rect.height))

    scroll_ratio = (new_thumb_y - VIEWPORT_TOP) / track_height

    PC_STATUS_STATE.scroll_offset = (scroll_ratio * PC_STATUS_STATE.max_scroll)

def handle_pc_status_mouse_up(event):
    if event.button == 1:
        PC_STATUS_STATE.dragging_thumb = False

def handle_pc_status_press(event):
    if PC_STATUS_STATE.dragging_thumb:
        return

    viewport = pygame.Rect(
        24,
        VIEWPORT_TOP,
        SCREEN_WIDTH - SCROLLBAR_RIGHT_MARGIN - SCROLLBAR_WIDTH -32,
        VIEWPORT_HEIGHT
    )

    if viewport.collidepoint(event.pos):
        PC_STATUS_STATE.press_position = event.pos
        PC_STATUS_STATE.last_pointer_y = event.pos[1]
        PC_STATUS_STATE.swiping = False

def handle_pc_status_swipe(event):
    if PC_STATUS_STATE.press_position is None:
        return

    if PC_STATUS_STATE.dragging_thumb:
        return

    current_y = event.pos[1]
    start_y = PC_STATUS_STATE.press_position[1]

    if not PC_STATUS_STATE.swiping:
        if abs(current_y - start_y) < DRAG_THRESHOLD:
            return

        PC_STATUS_STATE.swiping = True

    delta_y = current_y - PC_STATUS_STATE.last_pointer_y

    PC_STATUS_STATE.scroll_offset -= delta_y

    PC_STATUS_STATE.scroll_offset = max(0, min(PC_STATUS_STATE.scroll_offset, PC_STATUS_STATE.max_scroll))

    PC_STATUS_STATE.last_pointer_y = current_y

def handle_pc_status_release(event):
    if event.button != 1:
        return
    
    PC_STATUS_STATE.press_position = None
    PC_STATUS_STATE.last_pointer_y = None
    PC_STATUS_STATE.swiping = False

def draw_connection_details(screen, rect, connection_status):
    label_font = load_font("Inter_18pt-Regular.ttf", 13)
    value_font = load_font("Inter_18pt-Bold.ttf", 17)

    connected = connection_status.get("connected", False)
    pc_name = connection_status.get("pc_name") or "Not Connected"
    last_connected = connection_status.get("last_connected")
    latency = connection_status.get("latency")
    latency_text = f"{latency:.1f} ms" if latency is not None else "Measuring..."

    if last_connected:
        last_connected = datetime.fromtimestamp(last_connected).strftime("%b, %d, %Y %I:%M %p")
    else:
        last_connected = "Never"

    status_text = "Connected" if connected else "Disconnected"
    status_color = (52, 211, 153) if connected else (248, 113, 113)

    details = [
        ("Connection", status_text, status_color),
        ("PC Name", pc_name, WHITE),
        ("Last Connected", last_connected, WHITE),
        ("Latency", latency_text, CYAN)
    ]

    start_x = rect.x + 24
    start_y = rect.y + 65
    column_gap = 220

    for index, (label, value, color) in enumerate(details):
        x = start_x + index * column_gap

        label_surface = label_font.render(label, True, MUTED)
        value_surface = value_font.render(value, True, color)

        screen.blit(label_surface, (x, start_y))
        screen.blit(value_surface, (x, start_y + 23))

def truncate_text(text, font, max_width):
    if font.size(text)[0] <= max_width:
        return text

    while text and font.size(text + "...")[0] > max_width:
        text = text[:-1]

    return text + "..."

def draw_system_info(screen, rect, system_info):
    label_font = load_font("Inter_18pt-Regular.ttf", 13)
    value_font = load_font("Inter_18pt-Bold.ttf", 17)

    if not system_info.get("available"):
        value = "Waiting for system information..."
        text_surface = value_font.render(value, True, MUTED)
        screen.blit(text_surface, (rect.x + 24, rect.y + 70))
        return

    details = [
        ("Operating System", system_info.get("os") or "Unknown"),
        ("Processor", system_info.get("processor") or "Unknown"),
        ("Graphics", system_info.get("gpu") or "Unknown"),
        ("Architecture", system_info.get("architecture") or "Unknown"),
    ]

    positions = [
        (rect.x + 25, rect.y + 50),
        (rect.x + 480, rect.y + 50),
        (rect.x + 24, rect.y + 100),
        (rect.x + 480, rect.y + 100),
    ]

    for (label, value), (x, y) in zip(details, positions):
        label_surface = label_font.render(label, True, MUTED)
        value = truncate_text(value, value_font, 410)
        value_surface = value_font.render(value, True, WHITE)

        screen.blit(label_surface, (x, y))
        screen.blit(value_surface, (x, y + 18))

def draw_companion_details(screen, rect, system_info):
    label_font = load_font("Inter_18pt-Regular.ttf", 13)
    value_font = load_font("Inter_18pt-Bold.ttf", 17)

    details = [
        ("Handheld Version", VERSION),
        ("Companion Version", system_info.get("version") or "Unknown")
    ]

    start_x = rect.x + 24
    start_y = rect.y + 65
    column_gap = 300

    for index, (label, value) in enumerate(details):
        x = start_x + index * column_gap

        label_surface = label_font.render(label, True, MUTED)
        value_surface = value_font.render(value, True, WHITE)

        screen.blit(label_surface, (x, start_y))
        screen.blit(value_surface, (x, start_y + 23))