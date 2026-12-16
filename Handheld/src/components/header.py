import pygame
from src.assets import load_image

BACKGROUND = (10, 15, 61)
WHITE = (241, 245, 255)
CYAN = (34, 211, 238)
MUTED = (170, 185, 220)
STATUSCOLOR = {
    "disconnected": (248, 113, 113),
    "connected": (52, 211, 153),
    "connecting": (251, 191, 36)
}

def draw_header(screen, connection_status, show_home_button=False):
    pc = connection_status.get("pc_name")
    pc_name = pc if pc else "Not configured"
    connected = connection_status.get("connected")
    
    title_font = pygame.font.Font("assets/fonts/Inter_18pt-Bold.ttf", 23)
    subtitle_font = pygame.font.Font("assets/fonts/Inter_18pt-Bold.ttf", 10)
    status_font = pygame.font.Font("assets/fonts/Inter_18pt-Regular.ttf", 13)

    if show_home_button is False:
        logo = load_image("icons/logo.png")
        logo = pygame.transform.smoothscale(logo, (40, 40))
        screen.blit(logo, (32, 25))
        title_position = (84, 25)
        subtitle_position = (84, 54)

    if show_home_button is True:
        home_button = load_image("navigation/home.png")
        home_button = pygame.transform.smoothscale(home_button, (112, 48))
        screen.blit(home_button, (24, 24))
        title_position = (160, 25)
        subtitle_position = (160, 54)


    title = title_font.render("PeP-C", True, WHITE)
    subtitle = subtitle_font.render("PERSONAL PC COMPANION", True, MUTED)

    screen.blit(title, title_position)
    screen.blit(subtitle, subtitle_position)

    pc_text = status_font.render( "PC · " + f"{pc_name}", True, WHITE)
    screen.blit(pc_text, (824, 25))

    
    if connected:
        status_text = status_font.render("Connected", True, STATUSCOLOR["connected"])
        pygame.draw.circle(screen, STATUSCOLOR["connected"], (830, 53), 5)
    else:
        status_text = status_font.render("Disconnected", True, STATUSCOLOR["disconnected"])
        pygame.draw.circle(screen, STATUSCOLOR["disconnected"], (830, 53), 5)
    screen.blit(status_text, (845, 45))

    pygame.draw.line(
        screen,
        (48, 29, 112),
        (24, 90),
        (1000, 90),
        1
    )