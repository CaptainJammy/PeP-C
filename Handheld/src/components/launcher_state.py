class LauncherState:
    def __init__(self):
        self.scroll_offset = 0

        self.dragging_thumb = False
        self.swiping = False # Swiping T or F

        self.press_position = None #WYA big dawg
        self.last_pointer_y = None #WWYA big dawg

        self.max_scroll = 0 # How far up or down is allowed to scroll?

        self.thumb_drag_offset = 0 # Offset of where thumb clicks on scrollbar

    def update_max_scroll(self, content_height, viewport_height):
        self.max_scroll = max(0, content_height - viewport_height)

        self.scroll_offset = min(self.scroll_offset, self.max_scroll)