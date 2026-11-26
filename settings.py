"""
Global configuration, pastel theme colors, paths, fonts, and character metadata
for Digital Detective: Mystery of Cyber Town.
"""

import os
import pygame

# Logical virtual resolution (scaled cleanly to any window or fullscreen size)
BASE_WIDTH = 1280
BASE_HEIGHT = 720
FPS = 60
GAME_TITLE = "Digital Detective: Mystery of Cyber Town"

AVAILABLE_RESOLUTIONS = [
    (1280, 720),
    (1024, 576),
    (1440, 810),
    (1600, 900),
]

# Paths
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(ROOT_DIR, "assets")
IMAGES_DIR = os.path.join(ASSETS_DIR, "images")
AUDIO_DIR = os.path.join(ASSETS_DIR, "audio")
FONTS_DIR = os.path.join(ASSETS_DIR, "fonts")
DATA_DIR = os.path.join(ROOT_DIR, "data")
SAVE_FILE = os.path.join(DATA_DIR, "save.json")

# Pastel Cartoon Palette (Pastel Pink, Purple, Blue, Cream)
COLOR_CREAM = (255, 248, 238)
COLOR_CREAM_DARK = (245, 232, 216)
COLOR_PASTEL_PINK = (255, 182, 210)
COLOR_PINK_DEEP = (232, 112, 158)
COLOR_PASTEL_PURPLE = (206, 186, 244)
COLOR_PURPLE_DEEP = (128, 98, 192)
COLOR_PASTEL_BLUE = (164, 214, 250)
COLOR_BLUE_DEEP = (86, 152, 218)
COLOR_PASTEL_MINT = (166, 234, 204)
COLOR_MINT_DEEP = (68, 174, 132)
COLOR_PASTEL_YELLOW = (255, 232, 154)
COLOR_GOLD = (242, 192, 68)
COLOR_CORAL = (248, 136, 148)

COLOR_TEXT_DARK = (58, 44, 74)
COLOR_TEXT_MUTED = (114, 98, 136)
COLOR_WHITE = (255, 255, 255)
COLOR_OUTLINE = (72, 54, 94)
COLOR_SHADOW = (118, 98, 148, 70)

# Playable Detective Characters
CHARACTERS = [
    {
        "id": "detective_1",
        "name": "Detective Pip",
        "title": "Classic Investigator",
        "description": "Cermat, teliti, dan ahli membaca log aktivitas serta pola password!",
        "theme_color": (244, 214, 168),
        "accent_color": (132, 198, 248),
        "sheet": os.path.join(IMAGES_DIR, "characters", "detective_1_sheet.png"),
        "portrait": os.path.join(IMAGES_DIR, "characters", "detective_1_portrait.png"),
    },
    {
        "id": "detective_2",
        "name": "Detective Mira",
        "title": "Cyber Phishing Hunter",
        "description": "Cepat mengenali email palsu, tautan jebakan, dan trik rekayasa sosial!",
        "theme_color": (222, 186, 245),
        "accent_color": (255, 165, 198),
        "sheet": os.path.join(IMAGES_DIR, "characters", "detective_2_sheet.png"),
        "portrait": os.path.join(IMAGES_DIR, "characters", "detective_2_portrait.png"),
    },
    {
        "id": "detective_3",
        "name": "Detective Leo",
        "title": "Tech & Code Specialist",
        "description": "Jago menelusuri folder sistem, membasmi virus, dan memecahkan kode biner!",
        "theme_color": (152, 218, 246),
        "accent_color": (255, 232, 164),
        "sheet": os.path.join(IMAGES_DIR, "characters", "detective_3_sheet.png"),
        "portrait": os.path.join(IMAGES_DIR, "characters", "detective_3_portrait.png"),
    },
]

# Detective Ranks
RANKS = [
    (0, "Rookie Detective"),
    (150, "Junior Detective"),
    (350, "Smart Investigator"),
    (600, "Senior Detective"),
    (900, "Master Digital Detective"),
]

_FONT_CACHE = {}
_IMAGE_CACHE = {}


def get_font(style="regular", size=20):
    """Load and cache local TTF fonts."""
    key = (style, size)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    font_map = {
        "regular": "ui_regular.ttf",
        "bold": "ui_bold.ttf",
        "cartoon": "cartoon_bold.ttf",
        "mono": "mono_bold.ttf",
    }
    path = os.path.join(FONTS_DIR, font_map.get(style, "ui_regular.ttf"))
    if os.path.exists(path):
        font = pygame.font.Font(path, size)
    else:
        font = pygame.font.SysFont("arial", size, bold=(style != "regular"))
    _FONT_CACHE[key] = font
    return font


def load_image(path, scale_to=None):
    """Load and cache a PNG image safely."""
    key = (path, scale_to)
    if key in _IMAGE_CACHE:
        return _IMAGE_CACHE[key]
    if os.path.exists(path):
        surf = pygame.image.load(path).convert_alpha()
    else:
        surf = pygame.Surface(scale_to or (64, 64), pygame.SRCALPHA)
        surf.fill((255, 180, 210, 180))
    if scale_to is not None and surf.get_size() != scale_to:
        surf = pygame.transform.smoothscale(surf, scale_to)
    _IMAGE_CACHE[key] = surf
    return surf


def get_character_by_id(char_id):
    for ch in CHARACTERS:
        if ch["id"] == char_id:
            return ch
    return CHARACTERS[0]
