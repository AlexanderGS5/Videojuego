"""Constantes globales del juego."""
import os

# --- Rutas ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
SPRITES_DIR = os.path.join(ASSETS_DIR, "sprites")
LEVELS_DIR = os.path.join(ASSETS_DIR, "levels")
SOUNDS_DIR = os.path.join(ASSETS_DIR, "sounds")
BACKGROUNDS_DIR = os.path.join(ASSETS_DIR, "backgrounds")
DECORATIONS_DIR = os.path.join(ASSETS_DIR, "decorations")
CAVE_DIR = os.path.join(ASSETS_DIR, "cave")

# --- Mapa ---
TILE = 32
MAP_COLS, MAP_ROWS = 64, 17

# --- Ventana ---
WIDTH, HEIGHT = 1280, MAP_ROWS * TILE
FPS = 60
TITLE = "Fortaleza Oscura"
GAME_TITLE = TITLE

# --- Partida ---
NUM_LEVELS = 5
START_LIVES = 3

# --- Física ---
GRAVITY = 1800
MAX_FALL = 1100

# --- Jugador ---
PLAYER_SIZE = (30, 46)
PLAYER_SPEED = 260
PLAYER_JUMP = 640
PLAYER_MAX_HP = 100
START_AMMO = 30
MAX_AMMO = 99
PLAYER_START_AMMO = START_AMMO   # alias por compatibilidad
PLAYER_CHARACTERS = (
    ("Billy", "Hombre", "WarriorMan-Sheet"),
    ("Becca", "Mujer", "WarriorWoman-Sheet"),
)
DEFAULT_PLAYER_CHARACTER = "Becca"

# --- Combate ---
BULLET_SPEED = 780
BULLET_DAMAGE = 20
MELEE_DAMAGE = 35
MELEE_COOLDOWN = 0.35
POWER_TIME = 8.0                 # segundos de daño x2 tras un ítem "power"

# --- Spritesheets en cuadrícula (assets/sprites) ---
FRAME = 64          # tamaño de cada celda en píxeles
FRAMES = 6          # columnas por fila
FEET = 60           # alto desde el borde inferior de la celda hasta los pies del sprite

STATES = [
    "idle",     # 0
    "walk",     # 1
    "run",      # 2
    "jump",     # 3
    "attack",   # 4
    "shoot",    # 5
    "hurt",     # 6
    "death",    # 7
    "extra1",   # 8
    "extra2",   # 9
    "extra3",   # 10
    "extra4",   # 11
    "extra5",   # 12
    "extra6",   # 13
    "extra7",   # 14
]

# --- Tipos válidos en Tiled ---
ENEMY_KINDS = {"slime", "orc", "bat", "skeleton", "mushroom", "demon"}
ITEM_KINDS = {"health", "ammo", "key", "power"}

# --- Colores ---
C_BG = (18, 16, 28)
C_TEXT = (235, 235, 245)
C_ACCENT = (255, 200, 80)
C_HP = (220, 50, 50)
C_AMMO = (90, 180, 255)
