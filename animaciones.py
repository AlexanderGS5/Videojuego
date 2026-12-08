"""Carga de animaciones desde carpetas y desde spritesheets en cuadrícula."""
import os

import pygame

from settings import FRAME, FRAMES, FEET, SPRITES_DIR, STATES

_sheets = {}
WARRIOR_STATE_ROWS = {
    "idle": 0, "walk": 1, "run": 2, "attack": 8,
    "extra1": 4, "extra2": 5, "extra3": 6, "extra4": 7,
    "extra5": 9, "extra6": 10, "shoot": 12, "extra7": 13,
    "hurt": 22, "jump": 20, "death": 23,
}
SHEET_LAYOUTS = {
    "WarriorMan-Sheet": (80, 64, 48, 16),
    "WarriorWoman-Sheet": (80, 64, 48, 16),
    "bat": (150, 150, 85, 8),
    "orc": (150, 150, 100, 8),
    "skeleton": (150, 150, 100, 8),
    "mushroom": (150, 150, 100, 8),
    "demon": (100, 100, 82, 10),
    "slime_green": (32, 32, 32, 8),
}
SHEET_STATE_ROWS = {
    "WarriorMan-Sheet": WARRIOR_STATE_ROWS,
    "WarriorWoman-Sheet": WARRIOR_STATE_ROWS,
    "slime_green": {
        "idle": 0, "walk": 1, "hurt": 2,
    },
}
STRIP_ANIMATIONS = {
    "bat": {
        "idle": "flight.png",
        "walk": "flight.png",
        "attack": "attack.png",
        "hurt": "take_hit.png",
        "death": "death.png",
    },
    "orc": {
        "idle": "idle.png",
        "walk": "run.png",
        "attack": "attack.png",
        "hurt": "take_hit.png",
        "death": "death.png",
    },
    "skeleton": {
        "idle": "idle.png",
        "walk": "walk.png",
        "attack": "attack.png",
        "hurt": "take_hit.png",
        "death": "death.png",
        "shield": "shield.png",
    },
    "mushroom": {
        "idle": "idle.png",
        "walk": "run.png",
        "attack": "attack.png",
        "hurt": "take_hit.png",
        "death": "death.png",
    },
}
GRID_ANIMATIONS = {
    "demon": {
        "idle": ("idle.png", 5, 100, 100),
        "walk": ("idle2.png", 4, 100, 100),
        "attack": ("attacking.png", 6, 100, 100),
        "hurt": ("idle.png", 5, 100, 100),
        "death": ("death.png", 10, 100, 100),
        "skill1": ("skill1.png", 6, 100, 100),
        "summon": ("summon.png", 4, 100, 100),
        "summon_appear": ("summon_appear.png", 3, 50, 100),
        "summon_death": ("summon_death.png", 3, 50, 100),
    },
}


class AnimFolder:
    """Animación desde una carpeta con frames sueltos: <estado>_000.png, <estado>_001.png..."""

    def __init__(self, folder, scale=1.0):
        self.frames = {}
        self.scale = scale
        if not os.path.isdir(folder):
            raise FileNotFoundError(f"No existe la carpeta de animaciones: {folder}")
        for state in STATES:
            files = sorted(f for f in os.listdir(folder) if f.startswith(state + "_") and f.endswith(".png"))
            if not files:
                continue
            right = []
            for f in files:
                img = pygame.image.load(os.path.join(folder, f)).convert_alpha()
                if scale != 1.0:
                    w, h = img.get_size()
                    img = pygame.transform.scale(img, (int(w * scale), int(h * scale)))
                right.append(img)
            left = [pygame.transform.flip(i, True, False) for i in right]
            self.frames[state] = (right, left)
        self.state = "idle"
        self.t = 0.0
        self.speed = 10

    def set(self, state):
        if state not in self.frames:
            state = "idle" if "idle" in self.frames else next(iter(self.frames))
        if state != self.state:
            self.state = state
            self.t = 0.0

    def update(self, dt):
        self.t += dt

    def draw(self, surf, hitbox, facing, camx):
        right, left = self.frames[self.state]
        seq = right if facing >= 0 else left
        idx = int(self.t * self.speed) % len(seq)
        img = seq[idx]
        surf.blit(img, (hitbox.centerx - img.get_width() // 2 - camx,
                        hitbox.bottom - img.get_height()))


class Animator:
    """Carga animaciones desde hojas en cuadrícula o tiras separadas por estado."""

    DISTANCE_SYNCED = {"WarriorMan-Sheet", "WarriorWoman-Sheet"}
    SPEED = {
        "idle": 5, "walk": 10, "run": 14, "jump": 8,
        "attack": 14, "shoot": 14, "hurt": 8, "death": 8,
    }

    def __init__(self, name, scale=1.0):
        key = (name, scale)
        frame_w, frame_h, feet_y, columns = SHEET_LAYOUTS.get(
            name, (FRAME, FRAME, FEET, FRAMES))
        if key not in _sheets:
            data = {}
            strip_animations = STRIP_ANIMATIONS.get(name)
            grid_animations = GRID_ANIMATIONS.get(name)
            if strip_animations:
                for state, filename in strip_animations.items():
                    path = os.path.join(SPRITES_DIR, name + "_animations", filename)
                    sheet = pygame.image.load(path).convert_alpha()
                    if sheet.get_height() != frame_h or sheet.get_width() % frame_w:
                        raise ValueError(f"Tira de animación con dimensiones inválidas: {path}")
                    right = []
                    for col in range(sheet.get_width() // frame_w):
                        rect = pygame.Rect(col * frame_w, 0, frame_w, frame_h)
                        frame = sheet.subsurface(rect).copy()
                        if scale != 1.0:
                            frame = pygame.transform.scale(
                                frame, (int(frame_w * scale), int(frame_h * scale)))
                        right.append(frame)
                    left = [pygame.transform.flip(f, True, False) for f in right]
                    data[state] = (right, left)
            elif grid_animations:
                for state, (filename, columns, cell_w, cell_h) in grid_animations.items():
                    path = os.path.join(SPRITES_DIR, name + "_animations", filename)
                    sheet = pygame.image.load(path).convert_alpha()
                    if (sheet.get_width() % cell_w or sheet.get_height() % cell_h
                            or sheet.get_width() // cell_w != columns):
                        raise ValueError(f"Hoja de animación con dimensiones inválidas: {path}")
                    right = []
                    for row in range(sheet.get_height() // cell_h):
                        for col in range(columns):
                            rect = pygame.Rect(col * cell_w, row * cell_h, cell_w, cell_h)
                            frame = sheet.subsurface(rect).copy()
                            if not frame.get_bounding_rect().width:
                                continue
                            if scale != 1.0:
                                frame = pygame.transform.scale(
                                    frame, (int(cell_w * scale), int(cell_h * scale)))
                            right.append(frame)
                    if not right:
                        raise ValueError(f"Hoja de animación sin cuadros visibles: {path}")
                    left = [pygame.transform.flip(f, True, False) for f in right]
                    data[state] = (right, left)
            else:
                path = os.path.join(SPRITES_DIR, name + ".png")
                sheet = pygame.image.load(path).convert_alpha()
                state_rows = SHEET_STATE_ROWS.get(name, {})
                for index, state in enumerate(STATES):
                    row = state_rows.get(state, index)
                    right = []
                    for col in range(columns):
                        rect = pygame.Rect(col * frame_w, row * frame_h, frame_w, frame_h)
                        if rect.top >= sheet.get_height() or rect.left >= sheet.get_width():
                            break
                        frame = pygame.Surface((frame_w, frame_h), pygame.SRCALPHA)
                        frame.blit(sheet, (0, 0), rect.clip(sheet.get_rect()))
                        if not frame.get_bounding_rect().width:
                            break
                        if scale != 1.0:
                            frame = pygame.transform.scale(
                                frame, (int(frame_w * scale), int(frame_h * scale)))
                        right.append(frame)
                    if not right:
                        continue
                    left = [pygame.transform.flip(f, True, False) for f in right]
                    data[state] = (right, left)
            _sheets[key] = data
        self.data = _sheets[key]
        self.name = name
        self.width = int(frame_w * scale)
        self.walk_cycle_distance = float(self.width)
        self.feet = int(feet_y * scale)
        self.state = "idle"
        self.t = 0.0

    def set(self, state):
        if state not in self.data:
            state = "idle" if "idle" in self.data else next(iter(self.data))
        if state != self.state:
            self.state = state
            self.t = 0.0

    def update(self, dt, movement_distance=None):
        if (movement_distance is not None
                and self.name in self.DISTANCE_SYNCED
                and self.state in ("walk", "run")):
            self.t += abs(movement_distance) / self.walk_cycle_distance
        else:
            self.t += dt

    def draw(self, surf, hitbox, facing, camx):
        frames = self.data[self.state]
        seq = frames[0] if facing >= 0 else frames[1]
        speed = self.SPEED.get(self.state, 10)
        if self.name in self.DISTANCE_SYNCED and self.state in ("walk", "run"):
            idx = int(self.t * len(seq)) % len(seq)
        else:
            idx = int(self.t * speed) % len(seq)
        img = seq[idx]
        surf.blit(img, (hitbox.centerx - img.get_width() // 2 - camx, hitbox.bottom - self.feet))
