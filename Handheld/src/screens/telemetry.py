import pygame
from src.assets import load_font, load_image


BACKGROUND = (10, 15, 61)
WHITE = (241, 245, 255)
CYAN = (34, 211, 238)
MUTED = (170, 185, 220)

CARD_BACKGROUND = (22, 38, 83)
CARD_BORDER = (48, 69, 112)

FEATURE_BACKGROUND = (16, 29, 67)
BAR_COLOR = (52, 70, 106)
LINE_COLOR = (48, 29, 112)

SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 600

CARD_TOP = 118
CARD_TOP_HEIGHT = 188

CARD_BOTTOM = 322
CARD_BOTTOM_HEIGHT = 254

CARD_RECTS = {
    "cpu": pygame.Rect(24, CARD_TOP, 304, CARD_TOP_HEIGHT),
    "memory": pygame.Rect(344, CARD_TOP, 304, CARD_TOP_HEIGHT),
    "gpu": pygame.Rect(664, CARD_TOP, 336, CARD_TOP_HEIGHT),
    "storage": pygame.Rect(24, CARD_BOTTOM, 624, CARD_BOTTOM_HEIGHT),
    "network": pygame.Rect(664, CARD_BOTTOM, 336, CARD_BOTTOM_HEIGHT),
}

FONT_CACHE = {}

CPU_HISTORY_LIMIT = 60
cpu_usage_history = []

def record_cpu_reading(telemetry_data):
    cpu = telemetry_data.get("cpu", {})
    usage = cpu.get("usage")

    if usage is None:
        return

    cpu_usage_history.append(usage)

    if len(cpu_usage_history) > CPU_HISTORY_LIMIT:
        cpu_usage_history.pop(0)

def get_cached_font(name, size):
    key = (name, size)

    if key not in FONT_CACHE:
        FONT_CACHE[key] = load_font(name, size)

    return FONT_CACHE[key]

def draw_card_title(screen, title, x, y):
    font = get_cached_font("Inter_18pt-Bold.ttf", 18)
    text = font.render(title, True, WHITE)
    screen.blit(text, (x, y))

def draw_cpu_graph(screen, rect):
    if len(cpu_usage_history) < 2:
        return

    points = []

    for index, usage in enumerate(cpu_usage_history):
        x = rect.x + (index / (CPU_HISTORY_LIMIT - 1)) * rect.width
        y = rect.bottom - (usage/100) * rect.height

        points.append((int(x), int(y)))

    pygame.draw.lines(screen, CYAN, False, points, 2)

def draw_metric(screen, label, value, x, y):
    label_font = get_cached_font("Inter_18pt-Regular.ttf", 12)
    value_font = get_cached_font("Inter_18pt-Bold.ttf", 25)

    label_surface = label_font.render(label, True, MUTED)
    value_surface = value_font.render(str(value), True, WHITE)

    screen.blit(label_surface, (x, y))
    screen.blit(value_surface, (x, y + 18))

def draw_cpu_card(screen, rect, telemetry_data):
    cpu = telemetry_data.get("cpu", {})
    cpu_usage = cpu.get("usage")
    cpu_temperature = cpu.get("temperature")

    pygame.draw.rect(screen, CARD_BACKGROUND, rect, border_radius=12)
    pygame.draw.rect(screen, CARD_BORDER, rect, width=1, border_radius=12)

    draw_card_title(screen, "CPU", rect.x + 18, rect.y + 18)

    draw_metric(screen, "Usage (%)", f"{cpu_usage:.1f}%" if cpu_usage is not None else "N/A", rect.x + 18, rect.y + 65)
    draw_metric(screen, "Temperature", f"{cpu_temperature:.1f} °C" if cpu_temperature is not None else "N/A", rect.x + 142, rect.y + 65)

    history_rect = pygame.Rect(rect.x + 18, rect.y + 124, rect.width - 90, 45)
    pygame.draw.rect(screen, FEATURE_BACKGROUND, history_rect, border_radius=6)

    graph_rect = history_rect.inflate(-12, -14)
    draw_cpu_graph(screen, graph_rect)

    history_font = get_cached_font("Inter_18pt-Medium.ttf", 10)
    history_label = history_font.render("USAGE HISTORY", True, MUTED)

    screen.blit(history_label, (history_rect.x + 10, history_rect.y - 5))

def draw_memory_card(screen, rect, telemetry_data):
    memory = telemetry_data.get("memory")
    memory_usage = memory.get("usage")
    memory_used = memory.get("used")
    memory_total = memory.get("total")

    memory_used_gb = memory_used / (1024**3) if memory_used is not None else None
    memory_total_gb = memory_total / (1024**3) if memory_total is not None else None

    memory_usage_text = (f"{memory_usage:.1f} %" if memory_usage is not None else "N/A")
    memory_used_text  = (f"{memory_used_gb:.1f}" if memory_used_gb is not None else "N/A")
    memory_total_text  = (f"{memory_total_gb:.1f}" if memory_total_gb is not None else "N/A")

    pygame.draw.rect(screen, CARD_BACKGROUND, rect, border_radius=12)
    pygame.draw.rect(screen, CARD_BORDER, rect, width=1, border_radius=12)

    draw_card_title(screen, "MEMORY", rect.x + 18, rect.y + 18)

    draw_metric(screen, "Usage (%)", memory_usage_text, rect.x + 18, rect.y + 65)
    draw_metric(screen, "Usage / Total (GB)", memory_used_text + " / " + memory_total_text, rect.x + 142, rect.y + 65)

    usage_rect = pygame.Rect(rect.x + 18, rect.y + 147, rect.width - 90,  8)
    pygame.draw.rect(screen, BAR_COLOR, usage_rect, border_radius=4)

def draw_gpu_card(screen, rect, telemetry_data):
    pygame.draw.rect(screen, CARD_BACKGROUND, rect, border_radius=12)
    pygame.draw.rect(screen, CARD_BORDER, rect, width=1, border_radius=12)

    draw_card_title(screen, "GPU", rect.x + 18, rect.y + 18)

    draw_metric(screen, "Usage (%)", "N/A", rect.x + 18, rect.y + 65)
    draw_metric(screen, "Temperature (°C)", "N/A", rect.x + 142, rect.y + 65)

    pygame.draw.line(screen, LINE_COLOR, (rect.x + 18, rect.y + 126), (rect.x + 242, rect.y + 126), 1)

    vram_font = get_cached_font("Inter_18pt-Regular.ttf", 10)
    vram_label = vram_font.render("VRAM USAGE", True, MUTED)

    screen.blit(vram_label, (rect.x + 18, rect.y + 145))

    usage_font = get_cached_font("Inter_18pt-Bold.ttf", 16)
    usage_label = usage_font.render("N/A", True, WHITE)

    screen.blit(usage_label, (rect.x + 155, rect.y + 140))

def draw_storage_card(screen, rect, telemetry_data):
    pygame.draw.rect(screen, CARD_BACKGROUND, rect, border_radius=12)
    pygame.draw.rect(screen, CARD_BORDER, rect, width=1, border_radius=12)

    draw_card_title(screen, "Storage", rect.x + 18, rect.y + 18)

    pygame.draw.rect(screen, FEATURE_BACKGROUND, pygame.Rect(rect.x + 18, rect.y + 66, 474, 68), border_radius=9)

    pygame.draw.rect(screen, FEATURE_BACKGROUND, pygame.Rect(rect.x + 18, rect.y + 146, 474, 68), border_radius=9)

    drive_font = get_cached_font("Inter_18pt-Bold.ttf", 16)
    cdrive_label = drive_font.render("C:", True, WHITE)
    ddrive_label = drive_font.render("D:", True, WHITE)

    screen.blit(cdrive_label, (rect.x + 30, rect.y + 78))
    screen.blit(ddrive_label, (rect.x + 30, rect.y + 158))

    usage_font = get_cached_font("Inter_18pt-Regular.ttf", 13)
    cusage_label = usage_font.render("N/A used / N/A total", True, WHITE)
    dusage_label = usage_font.render("N/A used / N/A total", True, WHITE)

    screen.blit(cusage_label, (rect.x + 95, rect.y + 75))
    screen.blit(dusage_label, (rect.x + 95, rect.y + 159))

    remaining_font = get_cached_font("Inter_18pt-Bold.ttf", 14)
    cremaining_label = remaining_font.render("N/A", True, WHITE)
    dremaining_label = remaining_font.render("N/A", True, WHITE)

    screen.blit(cremaining_label, (rect.x + 421, rect.y + 78))
    screen.blit(dremaining_label, (rect.x + 421, rect.y + 158))

    cbar = pygame.Rect(rect.x + 95, rect.y + 108, 360, 6)
    pygame.draw.rect(screen, BAR_COLOR, cbar, border_radius=3)

    dbar = pygame.Rect(rect.x + 95, rect.y + 188, 360, 6)
    pygame.draw.rect(screen, BAR_COLOR, dbar, border_radius=3)

def draw_network_card(screen, rect, telemetry_data):
    pygame.draw.rect(screen, CARD_BACKGROUND, rect, border_radius=12)
    pygame.draw.rect(screen, CARD_BORDER, rect, width=1, border_radius=12)

    draw_card_title(screen, "Network", rect.x + 18, rect.y + 18)

    download = load_image("telemetry/download.png")
    upload = load_image("telemetry/upload.png")

    download = pygame.transform.smoothscale(download, (18, 18))
    upload = pygame.transform.smoothscale(upload, (18, 18))

    screen.blit(download, (rect.x + 18, rect.y + 72))
    screen.blit(upload, (rect.x + 18, rect.y + 148))

    label_font = get_cached_font("Inter_18pt-Bold.ttf", 10)
    download_label = label_font.render("DOWNLOAD", True, MUTED)
    upload_label = label_font.render("UPLOAD", True, MUTED)

    screen.blit(download_label, (rect.x + 54, rect.y + 68))
    screen.blit(upload_label, (rect.x + 54, rect.y + 148))

    value_font = get_cached_font("Inter_18pt-Bold.ttf", 23)
    download_speed_label = value_font.render("N/A", True, WHITE)
    upload_speed_label = value_font.render("N/A", True, WHITE)

    screen.blit(download_speed_label, (rect.x + 54, rect.y + 88))
    screen.blit(upload_speed_label, (rect.x + 54, rect.y + 168))

    unit_font = get_cached_font("Inter_18pt-Regular.ttf", 11)
    unit_label = unit_font.render("Mbps", True, MUTED)

    screen.blit(unit_label, (rect.x + 131, rect.y + 99))
    screen.blit(unit_label, (rect.x + 131, rect.y + 179))

    pygame.draw.line(screen, LINE_COLOR, (rect.x + 18, rect.y + 131), (rect.x + 240, rect.y + 131), 1)








def draw_telemetry(screen, telemetry_data=None):
    screen.fill(BACKGROUND)

    draw_cpu_card(screen, CARD_RECTS["cpu"], telemetry_data)
    draw_memory_card(screen, CARD_RECTS["memory"], telemetry_data)
    draw_gpu_card(screen, CARD_RECTS["gpu"], telemetry_data)
    draw_storage_card(screen, CARD_RECTS["storage"], telemetry_data)
    draw_network_card(screen, CARD_RECTS["network"], telemetry_data)

