import pygame

from src.components.switch import SwitchAnimation, draw_switch, handle_switch_event

pygame.init()

screen = pygame.display.set_mode((400, 200))
pygame.display.set_caption("Switch Test")

clock = pygame.time.Clock()

enabled = False
animation = SwitchAnimation(enabled)

running = True

while running:
    dt = clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        enabled, clicked = handle_switch_event(event, pygame.Rect(100, 80, 52, 30), enabled)
        if clicked:
            animation.animate_to(enabled)

    animation.update(dt)

    screen.fill((10, 15, 61))
    draw_switch(screen, 100, 80, animation)

    pygame.display.flip()

pygame.quit()