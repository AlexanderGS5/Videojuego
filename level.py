"""Carga de niveles hechos en Tiled (.tmx) con pytmx."""
import os

import pygame
from pytmx.util_pygame import load_pygame

from settings import *

_BACKGROUND_SPECS = {
    "autumn": (
        ("layer_5.png", 0.02),
        ("castle_autumn.png", 0.08),
        ("layer_4.png", 0.16),
        ("layer_3.png", 0.28),
        ("layer_2.png", 0.42),
        ("layer_1.png", 0.56),
    ),
    "forest": (
        ("forest_layer_5.png", 0.02),
        ("forest_castle.png", 0.08),
        ("forest_layer_4.png", 0.16),
        ("forest_layer_3.png", 0.28),
        ("forest_layer_2.png", 0.42),
        ("forest_layer_1.png", 0.56),
    ),
    "winter": (
        ("winter_castle.png", 0.08),
        ("winter_layer_2.png", 0.42),
        ("winter_layer_1.png", 0.56),
    ),
    "cave_approach": (
        ("approach_background.png", 0.02),
        ("approach_mist.png", 0.22),
    ),
    "cave": (
        ("cave_background.png", 0.04),
        ("cave_foreground.png", 0.18),
        ("cave_water.png", 0.36),
    ),
}
_LEVEL_BACKGROUNDS = {
    1: "forest",
    2: "winter",
    3: "autumn",
    4: "cave_approach",
    5: "cave",
}
_BACKGROUND_CACHE = {}

_DECORATION_SPECS = {
    "tent": ("decor.png", (0, 32, 64, 64)),
    "bush_green": ("decor.png", (0, 416, 32, 32)),
    "bush_snow": ("decor.png", (0, 480, 32, 32)),
    "grave": ("decor.png", (192, 96, 32, 32)),
    "cross": ("decor.png", (256, 96, 32, 32)),
    "pumpkin": ("decor.png", (320, 96, 32, 32)),
    "furnace": ("furnace_sawmill.png", (0, 0, 64, 64)),
    "sawmill": ("furnace_sawmill.png", (0, 64, 64, 64)),
    "alchemy_herbs": ("alchemy_decor.png", (0, 0, 64, 64)),
    "alchemy_table": ("alchemy_decor.png", (64, 0, 64, 64)),
    "alchemy_flowers": ("alchemy_decor.png", (128, 0, 64, 64)),
}
_CAVE_DECORATION_SPECS = {
    "approach_tree_1": ("approach_props.png", (0, 0, 288, 288)),
    "approach_tree_2": ("approach_props.png", (288, 0, 192, 288)),
    "approach_rock": ("approach_props.png", (0, 384, 288, 192)),
    "cave_rock_1": ("cave_props.png", (0, 0, 96, 192)),
    "cave_rock_2": ("cave_props.png", (96, 0, 96, 192)),
    "cave_roof_1": ("cave_tiles_source.png", (144, 144, 48, 48)),
    "cave_roof_2": ("cave_tiles_source.png", (192, 144, 48, 48)),
}
_DECORATION_SHEETS = {}
_DECORATION_CACHE = {}
_BIRD_FRAMES = None
_SNOW_OVERLAY = None
_PORTAL_ASSETS = None


def _load_portal_assets():
    global _PORTAL_ASSETS
    if _PORTAL_ASSETS is None:
        path = os.path.join(DECORATIONS_DIR, "dimensional_portal.png")
        sheet = pygame.image.load(path).convert_alpha()
        if sheet.get_size() != (96, 64):
            raise ValueError(f"La hoja dimensional_portal.png debe medir 96x64: {path}")

        frames, locked_frames = [], []
        for row in range(2):
            for col in range(3):
                source = sheet.subsurface((col * 32, row * 32, 32, 32)).copy()
                frame = pygame.transform.scale(source, (64, 64))
                locked = frame.copy()
                locked.set_alpha(145)
                frames.append(frame)
                locked_frames.append(locked)

        glows = {}
        for active, color in ((True, (55, 255, 140)), (False, (255, 75, 90))):
            glow = pygame.Surface((82, 82), pygame.SRCALPHA)
            pygame.draw.ellipse(glow, (*color, 35), (8, 7, 66, 68))
            pygame.draw.ellipse(glow, (*color, 85), (11, 10, 60, 62), 2)
            glows[active] = glow
        _PORTAL_ASSETS = (tuple(frames), tuple(locked_frames), glows)
    return _PORTAL_ASSETS


def _load_decoration(name):
    if name in _DECORATION_SPECS:
        folder = DECORATIONS_DIR
        filename, crop = _DECORATION_SPECS[name]
    elif name in _CAVE_DECORATION_SPECS:
        folder = CAVE_DIR
        filename, crop = _CAVE_DECORATION_SPECS[name]
    else:
        raise ValueError(f"Decoración desconocida: {name}")
    if name not in _DECORATION_CACHE:
        sheet_key = (folder, filename)
        if sheet_key not in _DECORATION_SHEETS:
            path = os.path.join(folder, filename)
            _DECORATION_SHEETS[sheet_key] = pygame.image.load(path).convert_alpha()
        sheet = _DECORATION_SHEETS[sheet_key]
        rect = pygame.Rect(crop)
        if not sheet.get_rect().contains(rect):
            raise ValueError(f"Recorte inválido para decoración {name}: {rect}")
        _DECORATION_CACHE[name] = sheet.subsurface(rect).copy()
    return _DECORATION_CACHE[name]


def _load_bird_frames():
    global _BIRD_FRAMES
    if _BIRD_FRAMES is None:
        path = os.path.join(DECORATIONS_DIR, "birds.png")
        sheet = pygame.image.load(path).convert_alpha()
        if sheet.get_size() != (12, 24):
            raise ValueError(f"La hoja birds.png debe medir 12x24: {path}")
        _BIRD_FRAMES = tuple(
            pygame.transform.scale(
                sheet.subsurface((0, frame * 4, 12, 4)).copy(), (48, 16)
            )
            for frame in range(6)
        )
    return _BIRD_FRAMES


def _load_snow_overlay():
    global _SNOW_OVERLAY
    if _SNOW_OVERLAY is None:
        path = os.path.join(DECORATIONS_DIR, "snow_blizzard.png")
        sheet = pygame.image.load(path).convert_alpha()
        frame = pygame.Rect(0, 0, 484, 274)
        if not sheet.get_rect().contains(frame):
            raise ValueError(f"Hoja de ventisca demasiado pequeña: {path}")
        tile = sheet.subsurface(frame).copy()
        _SNOW_OVERLAY = pygame.Surface(
            (WIDTH + frame.width, HEIGHT + frame.height), pygame.SRCALPHA
        )
        for y in range(0, _SNOW_OVERLAY.get_height(), frame.height):
            for x in range(0, _SNOW_OVERLAY.get_width(), frame.width):
                _SNOW_OVERLAY.blit(tile, (x, y))
        _SNOW_OVERLAY.set_alpha(75)
    return _SNOW_OVERLAY


def _load_background_layers(world_width, theme):
    if theme not in _BACKGROUND_SPECS:
        raise ValueError(f"Tema de fondo desconocido: {theme}")
    cache_key = (world_width, theme)
    if cache_key not in _BACKGROUND_CACHE:
        layers = []
        for filename, parallax in _BACKGROUND_SPECS[theme]:
            folder = CAVE_DIR if theme in {"cave_approach", "cave"} else BACKGROUNDS_DIR
            path = os.path.join(folder, filename)
            source = pygame.image.load(path).convert_alpha()
            if theme in {"cave_approach", "cave"}:
                image = pygame.transform.scale(source, (world_width, HEIGHT))
            else:
                scaled_height = round(source.get_height() * world_width / source.get_width())
                image = pygame.transform.scale(source, (world_width, scaled_height))
            layers.append((image, parallax))
        _BACKGROUND_CACHE[cache_key] = tuple(layers)
    return _BACKGROUND_CACHE[cache_key]


class Door:
    def __init__(self, rect):
        self.rect = rect
        self.open = False


class Level:
    def __init__(self, number):
        self.number = number
        tmx = load_pygame(os.path.join(LEVELS_DIR, f"level{number}.tmx"))
        props = tmx.properties
        self.cols, self.rows = tmx.width, tmx.height
        self.width, self.height = self.cols * TILE, self.rows * TILE
        self.title = props.get("title", f"Nivel {number}")
        self.music = props.get("music", f"music_{number}.wav")
        self.requires_clear = bool(props.get("requires_clear", False))
        self.sky_top = self._color(props.get("sky_top", "40,60,110"))
        self.sky_bottom = self._color(props.get("sky_bottom", "150,180,220"))
        self.background_layers = _load_background_layers(
            self.width, _LEVEL_BACKGROUNDS[number]
        )
        self.decorations = []
        self.bird_flocks = []
        self.snow_overlay = _load_snow_overlay() if number == 2 else None

        # --- capa de tiles: colisiones + imagen pre-renderizada ---
        ground = tmx.get_layer_by_name("ground")
        self.solid = set()
        for x, y, gid in ground:
            if gid:
                self.solid.add((x, y))
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        for x, y, img in ground.tiles():
            self.image.blit(img, (x * TILE, y * TILE))

        # --- capa de objetos ---
        self.player_start = (64, 448)
        self.goal = None
        self.doors = []
        self.enemy_objs = []     # (tipo, objeto)
        self.items = []          # (tipo, centro)
        self.hints = []          # (rect, texto)
        routes = {}
        for obj in tmx.get_layer_by_name("objects"):
            rect = pygame.Rect(int(obj.x), int(obj.y), int(obj.width), int(obj.height))
            p = obj.properties or {}
            name = obj.name
            if name == "player_start":
                self.player_start = (rect.centerx, rect.bottom)
            elif name == "goal":
                self.goal = rect
            elif name == "door":
                self.doors.append(Door(rect))
            elif name == "hint":
                self.hints.append((rect, p.get("text", "")))
            elif name == "decoration":
                sprite = p["sprite"]
                if sprite == "birds":
                    self.bird_flocks.append((rect.x, rect.y))
                else:
                    image = _load_decoration(sprite)
                    self.decorations.append(
                        (image, pygame.Rect(rect.x, rect.y, image.get_width(), image.get_height()))
                    )
            elif name == "waypoint":
                routes.setdefault(p.get("route", "a"), []).append((p.get("idx", 0), rect.centerx, rect.centery))
            elif name in ENEMY_KINDS:
                self.enemy_objs.append((name, obj))
            elif name in ITEM_KINDS:
                self.items.append((name, rect.center))
        self.routes = {k: [(x, y) for _, x, y in sorted(v)] for k, v in routes.items()}

    # ------------------------------------------------------------------
    @staticmethod
    def _color(text):
        return tuple(int(c) for c in str(text).split(","))

    def draw_decorations(self, screen, camera_x):
        for image, rect in self.decorations:
            screen.blit(image, (rect.x - camera_x, rect.y))
        if self.bird_flocks:
            frame = _load_bird_frames()[(pygame.time.get_ticks() // 120) % 6]
            for x, y in self.bird_flocks:
                screen.blit(frame, (x - camera_x, y))

    def draw_snow(self, screen):
        if self.snow_overlay is not None:
            frame_width, frame_height = 484, 274
            ticks = pygame.time.get_ticks()
            x = (ticks // 70) % frame_width
            y = (ticks // 110) % frame_height
            screen.blit(
                self.snow_overlay,
                (0, 0),
                pygame.Rect(x, y, WIDTH, HEIGHT),
            )

    def draw_goal_portal(self, screen, camera_x, active):
        if self.goal is None:
            return None
        frames, locked_frames, glows = _load_portal_assets()
        frame_index = (pygame.time.get_ticks() // 90) % len(frames)
        frame = frames[frame_index] if active else locked_frames[frame_index]
        portal = pygame.Rect(0, 0, 64, 64)
        portal.midbottom = (self.goal.centerx - camera_x, self.goal.bottom)
        glow = glows[active]
        screen.blit(glow, glow.get_rect(center=portal.center))
        screen.blit(frame, portal)

        if not active:
            cx, cy = portal.center
            shackle = [(cx - 6, cy - 3), (cx - 6, cy - 8), (cx - 3, cy - 12),
                       (cx, cy - 13), (cx + 3, cy - 12), (cx + 6, cy - 8),
                       (cx + 6, cy - 3)]
            pygame.draw.lines(screen, (255, 151, 155), False, shackle, 3)
            lock_body = pygame.Rect(cx - 10, cy - 3, 20, 17)
            pygame.draw.rect(screen, (50, 20, 31), lock_body, border_radius=3)
            pygame.draw.rect(screen, (255, 111, 121), lock_body, 2, border_radius=3)
            pygame.draw.circle(screen, (255, 218, 164), (cx, cy + 3), 2)
            pygame.draw.rect(screen, (255, 218, 164), (cx - 1, cy + 4, 2, 5))
        return portal

    # ------------------------------------------------------------------
    def is_solid_px(self, x, y):
        """¿Hay algo sólido en el píxel (x, y)? Los bordes laterales cuentan como pared."""
        if x < 0 or x >= self.width:
            return True
        if (int(x) // TILE, int(y) // TILE) in self.solid:
            return True
        return any(not d.open and d.rect.collidepoint(x, y) for d in self.doors)

    def solids_near(self, rect):
        """Rects sólidos (tiles y puertas cerradas) que podrían tocar a `rect`."""
        x0, x1 = max(rect.left // TILE, 0), min(rect.right // TILE, self.cols - 1)
        y0, y1 = max(rect.top // TILE, 0), min(rect.bottom // TILE, self.rows - 1)
        out = []
        for ty in range(y0, y1 + 1):
            for tx in range(x0, x1 + 1):
                if (tx, ty) in self.solid:
                    out.append(pygame.Rect(tx * TILE, ty * TILE, TILE, TILE))
        out.extend(d.rect for d in self.doors if not d.open and d.rect.colliderect(rect))
        return out
