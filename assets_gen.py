"""Genera los recursos de prueba del juego (tileset, sprites, sonidos y niveles .tmx).

Solo crea los archivos que NO existen, así que puedes reemplazar cualquier PNG/WAV/TMX
por el tuyo y no se sobrescribirá. Para regenerar todo:  python assets_gen.py --force
"""
import html
import math
import os
import random
import sys
import wave
from array import array

import pygame

from settings import *

RATE = 22050
COLS, ROWS = MAP_COLS, MAP_ROWS
TILESET_COLUMNS = 9
TILESET_ROWS = 18
THEME_START_ROWS = {"green": 0, "autumn": 6, "ice": 12}


# ======================================================================
# TILESET
# ======================================================================
def make_tileset(path):
    source = os.path.join(LEVELS_DIR, "floor_tiles_source.png")
    if not os.path.isfile(source):
        raise FileNotFoundError(f"No existe el atlas de plataformas: {source}")
    tileset = pygame.image.load(source)
    if tileset.get_size() != (TILE * TILESET_COLUMNS, TILE * TILESET_ROWS):
        raise ValueError(f"El atlas debe medir {TILE * TILESET_COLUMNS}x{TILE * TILESET_ROWS}: {source}")
    pygame.image.save(tileset, path)


# ======================================================================
# SPRITES (hojas de 4 columnas x 5 filas, cuadros de 48x48)
# ======================================================================
def humanoid(state, f, skin, cloth, dark, weapon, wide=0, horns=False, ribs=False,
             gun=False, eye=(20, 20, 20)):
    s = pygame.Surface((FRAME, FRAME), pygame.SRCALPHA)
    bob_pattern = (0, -1, 0, -1)
    bob = bob_pattern[f % len(bob_pattern)] if state == "idle" else 0
    cx = 24 + (-2 if state == "hurt" else 0)
    bw = 8 + wide
    swing_pattern = (-4, 0, 4, 0)
    swing = swing_pattern[f % len(swing_pattern)] if state == "walk" else 0
    ly, lh = (36, 8) if state == "jump" else (34, 12)
    pygame.draw.rect(s, dark, (cx - bw + 2 + swing, ly, 5, lh))
    pygame.draw.rect(s, dark, (cx + bw - 7 - swing, ly, 5, lh))
    top = 18 + bob
    pygame.draw.rect(s, cloth, (cx - bw, top, bw * 2, 17), border_radius=3)
    if ribs:
        for i in range(3):
            pygame.draw.line(s, dark, (cx - bw + 3, top + 4 + i * 4), (cx + bw - 3, top + 4 + i * 4), 1)
    pygame.draw.circle(s, skin, (cx, top - 7), 8)
    if horns:
        for sgn in (-1, 1):
            pygame.draw.polygon(s, (240, 230, 200), [(cx + sgn * 7, top - 12), (cx + sgn * 10, top - 22), (cx + sgn * 3, top - 14)])
    ex, ey = cx + 3, top - 8
    if state == "hurt":
        pygame.draw.line(s, eye, (ex - 2, ey - 2), (ex + 2, ey + 2), 2)
        pygame.draw.line(s, eye, (ex - 2, ey + 2), (ex + 2, ey - 2), 2)
    else:
        pygame.draw.circle(s, eye, (ex, ey), 2)
    ay = top + 4
    if state == "attack":
        ext = 4 + (f % 2) * 2
        pygame.draw.rect(s, skin, (cx + bw - 2, ay, ext, 4))
        if gun:
            pygame.draw.rect(s, (60, 60, 70), (cx + bw - 2 + ext, ay - 2, 10, 6))
            if f % 2 == 1:
                pygame.draw.circle(s, (255, 230, 90), (cx + bw + ext + 10, ay + 1), 4)
        else:
            pygame.draw.rect(s, weapon, (cx + bw - 2 + ext, ay - 1, 10, 3))
    else:
        pygame.draw.rect(s, skin, (cx + bw - 3, ay + 2, 4, 9))
        if gun:
            pygame.draw.rect(s, (60, 60, 70), (cx + bw - 2, ay + 9, 8, 4))
        else:
            pygame.draw.rect(s, weapon, (cx + bw - 1, ay + 9, 3, 9))
    if state == "hurt":
        s.fill((110, 0, 0, 0), special_flags=pygame.BLEND_RGB_ADD)
    return s


def slime(state, f):
    s = pygame.Surface((FRAME, FRAME), pygame.SRCALPHA)
    squash_pattern = (0, 2, 0, -2)
    sq = squash_pattern[f % len(squash_pattern)]
    w, h = 30 + sq * 2, 20 - sq
    if state == "walk":
        w, h = 32 + sq * 3, 19 - sq
    if state == "jump":
        w, h = 24, 30
    if state == "attack":
        w, h = 38, 16
    r = pygame.Rect(24 - w // 2, 46 - h, w, h)
    pygame.draw.ellipse(s, (70, 200, 90), r)
    pygame.draw.ellipse(s, (130, 235, 140), (r.left + 5, r.top + 3, w // 3, h // 4))
    ey = r.top + h // 3
    pygame.draw.circle(s, (255, 255, 255), (24 - 5, ey), 3)
    pygame.draw.circle(s, (255, 255, 255), (24 + 5, ey), 3)
    pygame.draw.circle(s, (20, 20, 20), (24 - 4, ey), 1)
    pygame.draw.circle(s, (20, 20, 20), (24 + 6, ey), 1)
    if state == "attack":
        pygame.draw.line(s, (20, 60, 30), (20, ey + 6), (28, ey + 6), 2)
    if state == "hurt":
        s.fill((120, 0, 0, 0), special_flags=pygame.BLEND_RGB_ADD)
    return s


def bat(state, f):
    t = pygame.Surface((FRAME, FRAME), pygame.SRCALPHA)
    flap_pattern = (-4, 0, 4, 0) if state == "idle" else (-10, -2, 8, -2)
    flap = flap_pattern[f % len(flap_pattern)]
    wing = (95, 60, 125)
    pygame.draw.polygon(t, wing, [(18, 34), (2, 30 + flap), (6, 40), (14, 40)])
    pygame.draw.polygon(t, wing, [(30, 34), (46, 30 + flap), (42, 40), (34, 40)])
    pygame.draw.ellipse(t, (60, 40, 90), (16, 30, 16, 12))
    pygame.draw.polygon(t, (60, 40, 90), [(18, 32), (18, 25), (22, 30)])
    pygame.draw.polygon(t, (60, 40, 90), [(30, 32), (30, 25), (26, 30)])
    pygame.draw.circle(t, (255, 60, 60), (21, 35), 2)
    pygame.draw.circle(t, (255, 60, 60), (27, 35), 2)
    if state == "attack":
        pygame.draw.polygon(t, (255, 255, 255), [(21, 39), (23, 39), (22, 43)])
        pygame.draw.polygon(t, (255, 255, 255), [(25, 39), (27, 39), (26, 43)])
    if state == "hurt":
        t.fill((120, 0, 0, 0), special_flags=pygame.BLEND_RGB_ADD)
    s = pygame.Surface((FRAME, FRAME), pygame.SRCALPHA)
    s.blit(t, (0, 3))
    return s


CHARACTERS = {
    "player": lambda st, f: humanoid(st, f, (240, 200, 160), (60, 120, 220), (40, 40, 70), None, gun=True),
    "orc": lambda st, f: humanoid(st, f, (90, 160, 70), (115, 80, 50), (60, 50, 40), (190, 190, 200), wide=3),
    "skeleton": lambda st, f: humanoid(st, f, (235, 235, 225), (205, 205, 195), (140, 140, 130), (160, 160, 170), ribs=True),
    "demon": lambda st, f: humanoid(st, f, (205, 45, 55), (125, 20, 45), (70, 10, 25), (255, 140, 0), wide=3, horns=True, eye=(255, 230, 0)),
    "slime": slime,
    "bat": bat,
}


def make_sheet(path, fn):
    sheet = pygame.Surface((FRAME * FRAMES, FRAME * len(STATES)), pygame.SRCALPHA)
    for r, st in enumerate(STATES):
        for c in range(FRAMES):
            sheet.blit(fn(st, c), (c * FRAME, r * FRAME))
    pygame.image.save(sheet, path)


# ======================================================================
# SONIDO
# ======================================================================
def _wave(kind, ph):
    if kind == "square":
        return 1.0 if ph < 0.5 else -1.0
    if kind == "tri":
        return 4 * abs(ph - 0.5) - 1
    if kind == "saw":
        return 2 * ph - 1
    return math.sin(2 * math.pi * ph)


def note(freq, dur, kind="square", vol=0.3):
    n = int(RATE * dur)
    out = []
    for i in range(n):
        if freq <= 0:
            out.append(0.0)
            continue
        ph = (freq * i / RATE) % 1.0
        env = min(1.0, i / (RATE * 0.01)) * (1 - i / n)
        out.append(_wave(kind, ph) * vol * env)
    return out


def sweep(f0, f1, dur, kind="square", vol=0.3):
    n = int(RATE * dur)
    out, ph = [], 0.0
    for i in range(n):
        f = f0 + (f1 - f0) * i / n
        ph = (ph + f / RATE) % 1.0
        out.append(_wave(kind, ph) * vol * (1 - i / n))
    return out


def noise(dur, vol=0.3, seed=1):
    rng = random.Random(seed)
    n = int(RATE * dur)
    return [rng.uniform(-1, 1) * vol * (1 - i / n) ** 2 for i in range(n)]


def save_wav(path, samples):
    data = array("h", (max(-32767, min(32767, int(v * 32767))) for v in samples))
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(data.tobytes())


def make_music(path, bpm, root, scale, kind, seed):
    rng = random.Random(seed)
    step = 60.0 / bpm / 2
    mel, bass = [], []
    idx = len(scale) // 2
    bass_deg = [0, 0, -5, -7]
    for i in range(32):
        idx = max(0, min(len(scale) - 1, idx + rng.choice([-2, -1, -1, 0, 1, 1, 2])))
        f = 0 if rng.random() < 0.2 else root * 2 ** (scale[idx] / 12)
        mel += note(f, step, kind, 0.16)
        if i % 4 == 0:
            bf = root / 2 * 2 ** (bass_deg[(i // 4) % 4] / 12)
            bass += note(bf, step * 4, "tri", 0.22)
    mix = [m + (bass[i] if i < len(bass) else 0.0) for i, m in enumerate(mel)]
    save_wav(path, mix)


def make_sfx(folder):
    arp = lambda notes, d, k, v: sum((note(n, d, k, v) for n in notes), [])
    fx = {
        "shoot": sweep(900, 300, 0.12, "square", 0.25),
        "melee": noise(0.10, 0.35, 2),
        "hit": noise(0.10, 0.5, 3),
        "hurt": sweep(420, 120, 0.25, "saw", 0.3),
        "enemy_die": sweep(520, 80, 0.30, "square", 0.3),
        "die": sweep(600, 60, 0.55, "saw", 0.35),
        "pickup": arp([660, 990], 0.07, "sine", 0.4),
        "powerup": sweep(400, 1300, 0.35, "square", 0.25),
        "jump": sweep(250, 620, 0.12, "sine", 0.35),
        "door": sweep(160, 90, 0.35, "saw", 0.3),
        "level_clear": arp([523, 659, 784, 1046], 0.13, "square", 0.25),
        "victory": arp([523, 659, 784, 1046, 784, 1046, 1318, 1568], 0.16, "square", 0.25),
        "gameover": arp([392, 330, 262, 196], 0.32, "tri", 0.4),
    }
    for name, samples in fx.items():
        p = os.path.join(folder, name + ".wav")
        if not os.path.exists(p):
            save_wav(p, samples)


MUSIC = {
    "music_menu": (100, 220.0, [0, 3, 5, 7, 10, 12, 15], "tri", 1),
    "music_1": (120, 261.6, [0, 2, 4, 7, 9, 12], "square", 2),
    "music_2": (105, 196.0, [0, 3, 5, 7, 10, 12, 15], "tri", 3),
    "music_3": (90, 174.6, [0, 1, 3, 5, 7, 8, 10, 12], "saw", 4),
    "music_4": (130, 220.0, [0, 3, 5, 7, 10, 12, 15], "square", 5),
    "music_5": (150, 146.8, [0, 1, 3, 5, 7, 8, 10, 12], "saw", 6),
}


# ======================================================================
# NIVELES TMX
# ======================================================================
def _props(props, indent="   "):
    if not props:
        return ""
    lines = [f"{indent}<properties>"]
    for k, v in props.items():
        if isinstance(v, bool):
            lines.append(f'{indent} <property name="{k}" type="bool" value="{str(v).lower()}"/>')
        elif isinstance(v, int):
            lines.append(f'{indent} <property name="{k}" type="int" value="{v}"/>')
        elif isinstance(v, float):
            lines.append(f'{indent} <property name="{k}" type="float" value="{v}"/>')
        else:
            lines.append(f'{indent} <property name="{k}" value="{html.escape(str(v), quote=True)}"/>')
    lines.append(f"{indent}</properties>")
    return "\n".join(lines) + "\n"


class LevelBuilder:
    """Construye un nivel en una cuadrícula y lo escribe como archivo Tiled (.tmx)."""

    def __init__(self, number, title, requires_clear, sky_top, sky_bottom, theme="green"):
        self.number, self.title, self.requires_clear = number, title, requires_clear
        self.sky_top, self.sky_bottom = sky_top, sky_bottom
        if theme not in THEME_START_ROWS:
            raise ValueError(f"Tema de plataformas desconocido: {theme}")
        self.theme_row = THEME_START_ROWS[theme]
        self.grid = [[0] * COLS for _ in range(ROWS)]
        self.objs = []

    def tile_gid(self, row, col):
        return (self.theme_row + row) * TILESET_COLUMNS + col + 1

    def floor(self, a, b):
        for x in range(a, b):
            col = 0 if x == a else 2 if x == b - 1 else 1
            self.grid[15][x] = self.tile_gid(0, col)
            self.grid[16][x] = self.tile_gid(1, col)

    def plat(self, x, y, n):
        for i in range(n):
            col = 0 if i == 0 else 2 if i == n - 1 else 1
            self.grid[y][x + i] = self.tile_gid(0, col)

    def wall(self, x, y0, y1):
        for y in range(y0, y1 + 1):
            self.grid[y][x] = self.tile_gid(1, 1)

    def obj(self, name, tx, ty, tw=1, th=1, **props):
        self.objs.append((name, tx * TILE, ty * TILE, tw * TILE, th * TILE, props))

    # atajos
    def enemy(self, kind, tx, ty, **props):
        self.obj(kind, tx, ty, **props)

    def item(self, kind, tx, ty):
        self.obj(kind, tx, ty)

    def decoration(self, sprite, tx, ty):
        self.obj("decoration", tx, ty, sprite=sprite)

    def hint(self, tx, tw, text):
        self.obj("hint", tx, 0, tw, ROWS, text=text)

    def route(self, name, points):
        for i, (tx, ty) in enumerate(points):
            self.obj("waypoint", tx, ty, route=name, idx=i)

    def write(self, path):
        out = ['<?xml version="1.0" encoding="UTF-8"?>']
        out.append(f'<map version="1.10" tiledversion="1.10.2" orientation="orthogonal" renderorder="right-down" '
                   f'width="{COLS}" height="{ROWS}" tilewidth="{TILE}" tileheight="{TILE}" infinite="0" '
                   f'nextlayerid="3" nextobjectid="{len(self.objs) + 1}">')
        out.append(_props({
            "title": self.title, "music": f"music_{self.number}.wav",
            "requires_clear": self.requires_clear,
            "sky_top": self.sky_top, "sky_bottom": self.sky_bottom,
        }, indent="").replace("\n", "\n ").rstrip(" "))
        out.append(f' <tileset firstgid="1" name="tileset" tilewidth="{TILE}" tileheight="{TILE}" tilecount="{TILESET_COLUMNS * TILESET_ROWS}" columns="{TILESET_COLUMNS}">')
        out.append(f'  <image source="tileset.png" width="{TILE * TILESET_COLUMNS}" height="{TILE * TILESET_ROWS}"/>')
        out.append(" </tileset>")
        out.append(f' <layer id="1" name="ground" width="{COLS}" height="{ROWS}">')
        out.append('  <data encoding="csv">')
        out.append(",\n".join(",".join(str(c) for c in row) for row in self.grid))
        out.append("</data>")
        out.append(" </layer>")
        out.append(' <objectgroup id="2" name="objects">')
        for i, (name, x, y, w, h, props) in enumerate(self.objs, start=1):
            out.append(f'  <object id="{i}" name="{name}" x="{x}" y="{y}" width="{w}" height="{h}">')
            out.append(_props(props, indent="   ").rstrip("\n") if props else "")
            out.append("  </object>")
        out.append(" </objectgroup>")
        out.append("</map>")
        text = "\n".join(line for line in out if line != "")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")


def level1():
    b = LevelBuilder(1, "Camino del Bosque", False, "90,160,230", "200,225,250", theme="green")
    b.floor(0, 18); b.floor(21, 43); b.floor(46, 64)
    b.plat(8, 12, 4); b.plat(15, 10, 4); b.plat(34, 12, 4)
    b.plat(39, 10, 4); b.plat(46, 12, 4)
    b.decoration("tent", 27, 13)
    b.decoration("bush_green", 15, 14)
    b.decoration("bush_green", 31, 14)
    b.decoration("bush_green", 57, 14)
    b.decoration("birds", 8, 2)
    b.decoration("birds", 45, 3)
    b.obj("player_start", 2, 14)
    b.obj("goal", 61, 13, 1, 2)
    for kind, tx, ty in [("ammo", 6, 14), ("ammo", 11, 11), ("health", 18, 9), ("ammo", 37, 11),
                         ("health", 42, 9), ("ammo", 47, 11), ("ammo", 52, 14)]:
        b.item(kind, tx, ty)
    b.enemy("slime", 22, 14, dist=128)
    b.enemy("slime", 40, 14, dist=128)
    b.enemy("slime", 50, 14, dist=96)
    b.enemy("slime", 31, 14, dist=72)
    b.enemy("slime", 9, 14, dist=72)
    b.enemy("slime", 16, 14, dist=48)
    b.enemy("slime", 58, 14, dist=72)
    b.hint(1, 7, "Muévete con A / D o las flechas  ·  Salta con W, flecha arriba o Espacio")
    b.hint(9, 6, "J o X = disparar (gasta munición)  ·  K o Z = golpe cuerpo a cuerpo")
    b.hint(23, 5, "Cuidado con los huecos: caer cuesta una vida")
    b.hint(31, 5, "Los botiquines restauran tu vida y la munición recarga tu arma")
    b.hint(55, 6, "Llega a la bandera para pasar al siguiente nivel")
    return b


def level2():
    b = LevelBuilder(2, "Guarida Helada", True, "150,195,220", "210,230,242", theme="ice")
    b.floor(0, 17); b.floor(20, 38); b.floor(41, 54); b.floor(57, 64)
    b.plat(8, 12, 4); b.plat(14, 10, 3); b.plat(26, 12, 5)
    b.plat(32, 10, 4); b.plat(38, 12, 3); b.plat(46, 12, 4); b.plat(53, 10, 4)
    b.decoration("bush_snow", 21, 14)
    b.decoration("bush_snow", 42, 14)
    b.obj("player_start", 2, 14)
    b.obj("goal", 61, 13, 1, 2)
    for kind, tx, ty in [("ammo", 3, 14), ("ammo", 9, 11), ("health", 27, 11), ("ammo", 33, 9),
                         ("health", 47, 11), ("ammo", 54, 9), ("health", 60, 14)]:
        b.item(kind, tx, ty)
    b.enemy("slime", 5, 14, dist=96)
    b.enemy("slime", 34, 14, dist=128)
    b.enemy("slime", 59, 14, dist=128)
    b.enemy("slime", 23, 14, dist=72)
    b.enemy("mushroom", 15, 14, dist=96)
    b.enemy("slime", 10, 14, dist=72)
    b.enemy("mushroom", 28, 14, dist=64)
    b.enemy("slime", 44, 14, dist=64)
    b.enemy("mushroom", 51, 14, dist=64)
    for name, pts in {"a": [(12, 11), (22, 9), (22, 13), (12, 13)],
                      "b": [(30, 12), (38, 9), (46, 12), (38, 13)],
                      "c": [(50, 10), (58, 12), (55, 8)]}.items():
        b.route(name, pts)
        b.enemy("bat", pts[0][0], pts[0][1], route=name)
    b.hint(2, 8, "Los murciélagos siguen una ruta de waypoints: dispárales a distancia")
    b.hint(55, 7, "La bandera se abre cuando eliminas a TODOS los enemigos")
    return b


def level3():
    b = LevelBuilder(3, "Catacumbas Selladas", False, "25,30,35", "60,70,80", theme="autumn")
    b.floor(0, 14); b.floor(17, 28); b.floor(31, 64)
    b.wall(40, 0, 10)
    b.obj("door", 40, 11, 1, 4)
    b.plat(8, 12, 3); b.plat(13, 10, 3); b.plat(21, 12, 4)
    b.plat(33, 12, 3); b.plat(36, 10, 3); b.plat(46, 12, 4)
    b.decoration("grave", 11, 14)
    b.decoration("cross", 32, 14)
    b.decoration("pumpkin", 53, 14)
    b.obj("player_start", 2, 14)
    b.obj("goal", 61, 13, 1, 2)
    for kind, tx, ty in [("ammo", 3, 14), ("ammo", 9, 11), ("health", 22, 11), ("ammo", 26, 14),
                         ("key", 37, 9), ("ammo", 44, 14), ("health", 50, 14), ("ammo", 57, 14),
                         ("health", 59, 14)]:
        b.item(kind, tx, ty)
    b.enemy("skeleton", 7, 14, dist=128)
    b.enemy("slime", 19, 14, dist=96)
    b.enemy("skeleton", 34, 14, dist=96)
    b.enemy("skeleton", 47, 14, dist=192)
    b.enemy("skeleton", 55, 14, dist=192)
    b.enemy("skeleton", 42, 14, dist=64)
    b.enemy("skeleton", 24, 14, dist=64)
    b.enemy("skeleton", 38, 14, dist=64)
    for name, pts in {
        "i": [(20, 8), (25, 6), (27, 9), (22, 12)],
        "j": [(48, 8), (55, 6), (61, 8), (55, 12)],
    }.items():
        b.route(name, pts)
        b.enemy("bat", pts[0][0], pts[0][1], route=name)
    b.hint(4, 6, "Los esqueletos te persiguen si te acercas, y regresan a su ruta si te alejas")
    b.hint(33, 7, "Recoge la llave y toca la puerta para abrirla")
    return b


def level4():
    b = LevelBuilder(4, "Umbral de la Caverna", True, "32,49,56", "42,60,65", theme="green")
    b.floor(0, 23); b.floor(26, 43); b.floor(46, 64)
    b.plat(10, 12, 4); b.plat(16, 10, 4); b.plat(31, 12, 4); b.plat(35, 10, 4)
    b.plat(49, 12, 5); b.plat(57, 10, 4)
    b.decoration("approach_tree_1", 8, 6)
    b.decoration("approach_tree_2", 31, 6)
    b.decoration("approach_rock", 46, 9)
    b.obj("player_start", 2, 14)
    b.obj("goal", 61, 13, 1, 2)
    for kind, tx, ty in [("ammo", 4, 14), ("health", 11, 11), ("ammo", 17, 9), ("health", 37, 9),
                         ("ammo", 41, 14), ("ammo", 53, 11), ("ammo", 58, 14), ("health", 59, 9)]:
        b.item(kind, tx, ty)
    b.enemy("orc", 14, 14, dist=192)
    b.enemy("orc", 34, 14, dist=160)
    b.enemy("skeleton", 40, 14, dist=160)
    b.enemy("skeleton", 56, 14, dist=192)
    b.enemy("skeleton", 28, 14, dist=72)
    b.enemy("orc", 48, 14, dist=72)
    b.enemy("mushroom", 7, 14, dist=72)
    b.enemy("slime", 19, 14, dist=48)
    for name, pts in {
        "d": [(20, 10), (30, 8), (24, 12)],
        "e": [(52, 10), (60, 8), (56, 12)],
        "f": [(31, 8), (36, 6), (41, 9), (36, 12)],
        "g": [(46, 10), (49, 7), (51, 11), (48, 13)],
    }.items():
        b.route(name, pts)
        b.enemy("bat", pts[0][0], pts[0][1], route=name)
    b.hint(2, 8, "Los orcos patrullan de A a B: resisten más disparos")
    return b


def level5():
    b = LevelBuilder(5, "Trono del Demonio", True, "19,26,30", "24,36,40", theme="ice")
    b.floor(0, 14); b.floor(17, 38); b.floor(41, 64)
    b.plat(8, 12, 4); b.plat(14, 10, 3); b.plat(26, 12, 4); b.plat(32, 10, 4)
    b.plat(37, 12, 4); b.plat(44, 10, 4); b.plat(56, 12, 4)
    b.decoration("cave_rock_1", 12, 0)
    b.decoration("cave_rock_2", 36, 1)
    b.decoration("cave_roof_1", 22, 1)
    b.decoration("cave_roof_2", 48, 2)
    b.obj("player_start", 2, 14)
    b.obj("goal", 61, 13, 1, 2)
    for kind, tx, ty in [("ammo", 3, 14), ("ammo", 9, 11), ("health", 27, 11), ("ammo", 33, 9),
                         ("health", 39, 11), ("power", 45, 9), ("ammo", 48, 14), ("ammo", 57, 11),
                         ("health", 59, 14)]:
        b.item(kind, tx, ty)
    b.enemy("skeleton", 12, 14, dist=128)
    b.enemy("skeleton", 30, 14, dist=128)
    b.enemy("orc", 36, 14, dist=160)
    b.enemy("skeleton", 44, 14, dist=128)
    b.enemy("demon", 52, 14, dist=200)
    b.enemy("skeleton", 21, 14, dist=64)
    b.enemy("mushroom", 7, 14, dist=64)
    b.enemy("skeleton", 25, 14, dist=48)
    b.enemy("slime", 41, 14, dist=48)
    b.enemy("mushroom", 49, 14, dist=48)
    b.enemy("skeleton", 58, 14, dist=64)
    for name, pts in {
        "f": [(14, 10), (10, 12), (18, 13)],
        "g": [(30, 8), (42, 7), (50, 11), (40, 12)],
        "h": [(22, 8), (25, 7), (27, 10), (22, 12)],
    }.items():
        b.route(name, pts)
        b.enemy("bat", pts[0][0], pts[0][1], route=name)
    b.hint(2, 8, "Último nivel: derrota al Demonio y a todos sus aliados")
    b.hint(44, 3, "El rayo azul te da velocidad y doble daño por unos segundos")
    return b


# ======================================================================
def generate_all(force=False):
    for d in (LEVELS_DIR, SPRITES_DIR, SOUNDS_DIR):
        os.makedirs(d, exist_ok=True)

    def need(p):
        return force or not os.path.exists(p)

    p = os.path.join(LEVELS_DIR, "tileset.png")
    if need(p):
        make_tileset(p)
    for name, fn in CHARACTERS.items():
        p = os.path.join(SPRITES_DIR, name + ".png")
        if need(p):
            make_sheet(p, fn)
    if force:
        for f in os.listdir(SOUNDS_DIR):
            if f.endswith(".wav"):
                os.remove(os.path.join(SOUNDS_DIR, f))
    make_sfx(SOUNDS_DIR)
    for name, (bpm, root, scale, kind, seed) in MUSIC.items():
        p = os.path.join(SOUNDS_DIR, name + ".wav")
        if need(p):
            make_music(p, bpm, root, scale, kind, seed)
    for i, fn in enumerate((level1, level2, level3, level4, level5), start=1):
        p = os.path.join(LEVELS_DIR, f"level{i}.tmx")
        if need(p):
            fn().write(p)


def ensure_assets():
    needed = [os.path.join(LEVELS_DIR, "level1.tmx"), os.path.join(SPRITES_DIR, "player.png"),
              os.path.join(SOUNDS_DIR, "shoot.wav"), os.path.join(SOUNDS_DIR, "music_5.wav")]
    if not all(os.path.exists(p) for p in needed):
        print("Generando recursos de prueba (solo la primera vez)...")
        generate_all()


if __name__ == "__main__":
    generate_all(force="--force" in sys.argv)
    print("Recursos generados en", ASSETS_DIR)
