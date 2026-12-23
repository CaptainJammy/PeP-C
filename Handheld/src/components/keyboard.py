import pygame

#Colors
KEY_BACKGROUND = (27, 55, 89)
KEY_BORDER = (54, 81, 121)
KEY_PRESSED = (21, 87, 116)
KEY_PRESSED_BORDER = (33, 195, 223)
KEY_TEXT = (241, 245, 255)

#Keyboard Origin
KEYBOARD_X = 24
KEYBOARD_Y = 190

#Function row
FUNCTION_KEY_WIDTH = 49.5
FUNCTION_KEY_HEIGHT = 48
FUNCTION_KEY_GAP = 5

# Number and letter rows
NUMBER_KEY_WIDTH = 56.28
LETTER_KEY_WIDTH = 61.3
STANDARD_KEY_HEIGHT = 52
STANDARD_KEY_GAP = 6
ROW_GAP = 6

#Special keys
MODIFIER_KEY_WIDTH = 71.84
SPACEBAR_WIDTH = 323.3
ARROW_KEY_WIDTH = 59.87

NUMBER_KEYS = [
    ("Esc", "escape", NUMBER_KEY_WIDTH),
    ("`", "grave", NUMBER_KEY_WIDTH),
    ("1", "1", NUMBER_KEY_WIDTH),
    ("2", "2", NUMBER_KEY_WIDTH),
    ("3", "3", NUMBER_KEY_WIDTH),
    ("4", "4", NUMBER_KEY_WIDTH),
    ("5", "5", NUMBER_KEY_WIDTH),
    ("6", "6", NUMBER_KEY_WIDTH),
    ("7", "7", NUMBER_KEY_WIDTH),
    ("8", "8", NUMBER_KEY_WIDTH),
    ("9", "9", NUMBER_KEY_WIDTH),
    ("0", "0", NUMBER_KEY_WIDTH),
    ("-", "minus", NUMBER_KEY_WIDTH),
    ("=", "equal", NUMBER_KEY_WIDTH),
    ("Backspace", "backspace", 110.08),
]

SHIFTED_LABELS = {
    "`": "~",
    "1": "!",
    "2": "@",
    "3": "#",
    "4": "$",
    "5": "%",
    "6": "^",
    "7": "&",
    "8": "*",
    "9": "(",
    "0": ")",
    "-": "_",
    "=": "+",
    "[": "{",
    "]": "}",
    "\\": "|",
    ";": ":",
    "'": '"',
    ",": "<",
    ".": ">",
    "/": "?"
}

QWERTY_KEYS = [
    ("Tab", "tab", 88.4),
    ("Q", "q", LETTER_KEY_WIDTH),
    ("W", "w", LETTER_KEY_WIDTH),
    ("E", "e", LETTER_KEY_WIDTH),
    ("R", "r", LETTER_KEY_WIDTH),
    ("T", "t", LETTER_KEY_WIDTH),
    ("Y", "y", LETTER_KEY_WIDTH),
    ("U", "u", LETTER_KEY_WIDTH),
    ("I", "i", LETTER_KEY_WIDTH),
    ("O", "o", LETTER_KEY_WIDTH),
    ("P", "p", LETTER_KEY_WIDTH),
    ("[", "left_bracket", LETTER_KEY_WIDTH),
    ("]", "right_bracket", LETTER_KEY_WIDTH),
    ("\\", "backslash", 74)
]

HOME_KEYS = [
    ("Caps", "caps_lock", 101.82),
    ("A", "a", LETTER_KEY_WIDTH),
    ("S", "s", LETTER_KEY_WIDTH),
    ("D", "d", LETTER_KEY_WIDTH),
    ("F", "f", LETTER_KEY_WIDTH),
    ("G", "g", LETTER_KEY_WIDTH),
    ("H", "h", LETTER_KEY_WIDTH),
    ("J", "j", LETTER_KEY_WIDTH),
    ("K", "k", LETTER_KEY_WIDTH),
    ("L", "l", LETTER_KEY_WIDTH),
    (";", "semicolon", LETTER_KEY_WIDTH),
    ("'", "'apostraphe'", LETTER_KEY_WIDTH),
    ("Enter", "enter", 127.88)
]

ZXCV_KEYS = [
    ("Shift", "left_shift", 148.5),
    ("Z", "z", LETTER_KEY_WIDTH),
    ("X", "x", LETTER_KEY_WIDTH),
    ("C", "c", LETTER_KEY_WIDTH),
    ("V", "v", LETTER_KEY_WIDTH),
    ("B", "b", LETTER_KEY_WIDTH),
    ("N", "n", LETTER_KEY_WIDTH),
    ("M", "m", LETTER_KEY_WIDTH),
    (",", "comma", LETTER_KEY_WIDTH),
    (".", "period", LETTER_KEY_WIDTH),
    ("/", "slash", LETTER_KEY_WIDTH),
    ("Shift", "right_shift", 148.5),
]

SPACEBAR_KEYS = [
    ("Ctrl", "left_ctrl", MODIFIER_KEY_WIDTH),
    ("Win", "left_win", MODIFIER_KEY_WIDTH),
    ("Alt", "left_alt", MODIFIER_KEY_WIDTH),
    ("", "space", SPACEBAR_WIDTH),
    ("Alt", "right_alt", MODIFIER_KEY_WIDTH),
    ("Ctrl", "right_ctrl", MODIFIER_KEY_WIDTH),
    ("←", "left", ARROW_KEY_WIDTH),
    ("↓", "down", ARROW_KEY_WIDTH),
    ("↑", "up", ARROW_KEY_WIDTH),
    ("→", "right", ARROW_KEY_WIDTH),
]

FUNCTION_KEYS = [
    ("F1", "f1", FUNCTION_KEY_WIDTH),
    ("F2", "f2", FUNCTION_KEY_WIDTH),
    ("F3", "f3", FUNCTION_KEY_WIDTH),
    ("F4", "f4", FUNCTION_KEY_WIDTH),
    ("F5", "f5", FUNCTION_KEY_WIDTH),
    ("F6", "f6", FUNCTION_KEY_WIDTH),
    ("F7", "f7", FUNCTION_KEY_WIDTH),
    ("F8", "f8", FUNCTION_KEY_WIDTH),
    ("F9", "f9", FUNCTION_KEY_WIDTH),
    ("F10", "f10", FUNCTION_KEY_WIDTH),
    ("F11", "f11", FUNCTION_KEY_WIDTH),
    ("F12", "f12", FUNCTION_KEY_WIDTH),
    ("Ins", "insert", FUNCTION_KEY_WIDTH),
    ("Del", "delete", FUNCTION_KEY_WIDTH),
    ("Home", "home", FUNCTION_KEY_WIDTH),
    ("End", "end", FUNCTION_KEY_WIDTH),
    ("PgUp", "pageup", FUNCTION_KEY_WIDTH),
    ("PgDn", "pagedown", FUNCTION_KEY_WIDTH),
]

KEYBOARD_ROWS = [
    (NUMBER_KEYS, KEYBOARD_Y),
    (QWERTY_KEYS, KEYBOARD_Y + 58),
    (HOME_KEYS, KEYBOARD_Y + 116),
    (ZXCV_KEYS, KEYBOARD_Y + 174),
    (SPACEBAR_KEYS, KEYBOARD_Y + 232),
    (FUNCTION_KEYS, KEYBOARD_Y + 294),
]

KEYMAP = {
    "escape": "esc",
    "grave": "`",
    "minus": "-",
    "equal": "=",
    "left_bracket": "[",
    "right_bracket": "]",
    "backslash": "\\",
    "semicolon": ";",
    "apostraphe": "'",
    "comma": ",",
    "period": ".",
    "slash": "/",
    "caps_lock": "capslock",
    "left_shift": "shiftleft",
    "right_shift": "shiftright",
    "left_ctrl": "ctrlleft",
    "right_ctrl": "ctrlright",
    "left_alt": "altleft",
    "right_alt": "altright",
    "left_win": "winleft",
    "right_win": "winright",
    "page up": "pageup",
    "page down": "pagedown"
}

MODIFIER_KEYS = {
    "left_shift",
    "right_shift",
    "left_ctrl",
    "right_ctrl",
    "left_alt",
    "right_alt",
    "left_win",
    "right_win"
}

def draw_key(screen, x, y, width, height, label, font, pressed=False):
    rect = pygame.Rect(x, y, width, height)

    background = KEY_PRESSED if pressed else KEY_BACKGROUND
    border = KEY_PRESSED_BORDER if pressed else KEY_BORDER

    pygame.draw.rect(screen, background, rect, border_radius=8)
    pygame.draw.rect(screen, border, rect, width=1, border_radius=8)

    text = font.render(label, True, KEY_TEXT)
    text_rect = text.get_rect(center=rect.center)

    screen.blit(text, text_rect)

    return rect

def draw_key_row(screen, keys, x, y, key_height, gap, font, pressed_keys, shift_active, caps_lock_active):
    key_rects = {}

    for label, key_id, width in keys:
        if len(label) == 1 and label.isalpha():
            uppercase_active = caps_lock_active ^ shift_active
            display_label = label.upper() if uppercase_active else label.lower()
        else:
            display_label = SHIFTED_LABELS.get(label, label) if shift_active else label
        rect = draw_key(screen, x, y, width, key_height, display_label, font, pressed=key_id in pressed_keys)

        key_rects[key_id] = rect
        x += width + gap
    return key_rects

def draw_keyboard(screen, font, pressed_keys=None, shift_active=False, caps_lock_active=False):
    if pressed_keys == None:
        pressed_keys = set()

    key_rects = {}

    for row, y in KEYBOARD_ROWS:
        row_rects = draw_key_row(screen, row, KEYBOARD_X, y, FUNCTION_KEY_HEIGHT if y == 484 else STANDARD_KEY_HEIGHT, FUNCTION_KEY_GAP if y == 484 else STANDARD_KEY_GAP, font, pressed_keys, shift_active, caps_lock_active)

        key_rects.update(row_rects)

    return key_rects
