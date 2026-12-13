class LauncherState:
    def __init__(self):
        self.scroll_offset = 0

        self.dragging_thumb = False
        self.swiping = False

        self.press_position = None
        self.last_pointer_y = None

        self.max_scroll = 0

    def update_max_scroll(self, content_height, viewport_height):
        self.max_scroll = max(0, content_height - viewport_height)

        self.scroll_offset = min(self.scroll_offset, self.max_scroll)