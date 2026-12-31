import pygame
TRACK_WIDTH = 52
TRACK_HEIGHT = 30
THUMB_DIAMETER = 22

ANIMATION_DURATION = 250 #In ms

OFF_COLOR = (32, 46, 80)
ON_COLOR = (34, 211, 238)
THUMB_COLOR = (241, 245, 255)

def ease_out_cubic(t):
    return 1 - (1 - t) ** 3

class SwitchAnimation:
    def __init__(self, initial_state=False):
        self.progress = 1.0 if initial_state else 0.0
        self.start_progress = self.progress
        self.target_progress = self.progress
        self.elapsed = ANIMATION_DURATION

    def animate_to(self, enabled):
        target = 1.0 if enabled else 0.0

        if target == self.target_progress:
            return

        self.start_progress = self.progress
        self.target_progress = target
        self.elapsed = 0

    def update(self, dt):
        if self.elapsed >= ANIMATION_DURATION:
            return

        self.elapsed = min(self.elapsed + dt, ANIMATION_DURATION)

        t = self.elapsed / ANIMATION_DURATION
        eased = ease_out_cubic(t)

        self.progress = (self.start_progress + (self.target_progress - self.start_progress) * eased)

def draw_switch(screen, x, y, animation):
    track_color = (
        OFF_COLOR[0] + (ON_COLOR[0] - OFF_COLOR[0]) * animation.progress,
        OFF_COLOR[1] + (ON_COLOR[1] - OFF_COLOR[1]) * animation.progress,
        OFF_COLOR[2] + (ON_COLOR[2] - OFF_COLOR[2]) * animation.progress
    )

    track_color = tuple(map(int, track_color))

    pygame.draw.rect(screen, track_color, (x, y, TRACK_WIDTH, TRACK_HEIGHT), border_radius=TRACK_HEIGHT // 2)

    thumb_padding = (TRACK_HEIGHT - THUMB_DIAMETER) // 2

    thumb_x = (x + thumb_padding + animation.progress * (TRACK_WIDTH - THUMB_DIAMETER - 2 * thumb_padding))

    thumb_y = y + thumb_padding

    pygame.draw.circle(screen, THUMB_COLOR, ((int(thumb_x + THUMB_DIAMETER / 2)), (int(thumb_y + THUMB_DIAMETER / 2))), THUMB_DIAMETER // 2)

def handle_switch_event(event, rect, current_state):
    if event.type != pygame.MOUSEBUTTONDOWN:
        return current_state, False

    if event.button != 1:
        return current_state, False

    if rect.collidepoint(event.pos):
        return not current_state, True

    return current_state, False