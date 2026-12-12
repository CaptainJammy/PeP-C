from pathlib import Path
import pygame



ASSET_DIR = Path(__file__).resolve().parent.parent / "assets" / "png"

ASSET_DIR_SVG = Path(__file__).resolve().parent.parent / "assets" / "svg"

FONT_DIR = Path(__file__).resolve().parent.parent / "assets" / "fonts"

IMAGE_CACHE = {}

def load_image(relative_path):
    if relative_path not in IMAGE_CACHE:
        image_path = ASSET_DIR / relative_path

        if not image_path.is_file():
            raise FileNotFoundError(
                f"Asset not found:{image_path}"
            )

        IMAGE_CACHE[relative_path] = (
            pygame.image.load(image_path).convert_alpha()
        )

    return IMAGE_CACHE[relative_path]

def load_font(relative_path, size):
    font_path = FONT_DIR / relative_path

    if not font_path.is_file():
        raise FileNotFoundError(
            f"Font not found: {font_path}"
        )

    return pygame.font.Font(str(font_path), size)



