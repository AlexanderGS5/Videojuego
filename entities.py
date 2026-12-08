"""Entidades: jugador, enemigos (3 tipos de patrullaje), balas y objetos."""
import math
import os

import pygame

from settings import *
from animaciones import Animator

_fonts = {}


def get_font(size):
    if size not in _fonts:
        _fonts[size] = pygame.font.Font(None, size)
    return _fonts[size]


# ======================================================================
# Cuerpo con física y colisiones contra el escenario
# ======================================================================
class Body:
    def __init__(self, size, midbottom):
        self.hitbox = pygame.Rect(0, 0, *size)
        self.hitbox.midbottom = (int(midbottom[0]), int(midbottom[1]))
        self.x, self.y = float(self.hitbox.x), float(self.hitbox.y)
        self.vx = self.vy = 0.0
        self.on_ground = False
        self.blocked_x = False
        self.facing = 1

    def sync(self):
        self.x, self.y = float(self.hitbox.x), float(self.hitbox.y)

    def move(self, level, dt, gravity=True):
        if gravity:
            self.vy = min(self.vy + GRAVITY * dt, MAX_FALL)
        # --- eje X ---
        self.x += self.vx * dt
        self.hitbox.x = round(self.x)
        self.blocked_x = False
        for r in level.solids_near(self.hitbox):
            if self.hitbox.colliderect(r):
                if self.vx > 0:
                    self.hitbox.right = r.left
                elif self.vx < 0:
                    self.hitbox.left = r.right
                self.x = float(self.hitbox.x)
                self.blocked_x = True
        # --- eje Y ---
        self.y += self.vy * dt
        self.hitbox.y = round(self.y)
        self.on_ground = False
        for r in level.solids_near(self.hitbox):
            if self.hitbox.colliderect(r):
                if self.vy > 0:
                    self.hitbox.bottom = r.top
                    self.on_ground = True
                elif self.vy < 0:
                    self.hitbox.top = r.bottom
                self.y = float(self.hitbox.y)
                self.vy = 0.0
        # Sondeo de 1 px bajo los pies: evita que on_ground parpadee por el redondeo
        if not self.on_ground and self.vy >= 0:
            probe = self.hitbox.move(0, 1)
            if any(probe.colliderect(r) for r in level.solids_near(probe)):
                self.on_ground = True
                self.vy = 0.0

    def clamp_x(self, width):
        self.hitbox.left = max(0, self.hitbox.left)
        self.hitbox.right = min(width, self.hitbox.right)
        self.x = float(self.hitbox.x)


# ======================================================================
# Jugador (hoja: assets/sprites/WarriorWoman-Sheet.png)
# ======================================================================
class Player(Body):
    def __init__(self, midbottom, hp, ammo, character_name=DEFAULT_PLAYER_CHARACTER):
        super().__init__(PLAYER_SIZE, midbottom)
        sheet_name = next(
            (sheet for name, _, sheet in PLAYER_CHARACTERS if name == character_name), None)
        if sheet_name is None:
            raise ValueError(f"Personaje desconocido: {character_name}")
        self.name = character_name
        self.anim = Animator(sheet_name, scale=1.5)
        self.hp, self.ammo, self.keys = hp, ammo, 0
        self.power = 0.0
        self.invuln = 1.2
        self.hurt_t = self.attack_t = 0.0
        self.shoot_cd = self.melee_cd = self.melee_t = 0.0
        self.melee_id = 0
        self.dead = False
        self.dead_t = 0.0
        self.jump_held = False
        self.jumping = False
        self.coyote = 0.0        # gracia para saltar justo después de dejar el suelo
        self.jump_buf = 0.0      # recuerda un salto presionado un instante antes de aterrizar

    def update(self, dt, keys, level, bullets, audio):
        for attr in ("invuln", "hurt_t", "attack_t", "shoot_cd", "melee_cd", "melee_t", "power",
                     "coyote", "jump_buf"):
            setattr(self, attr, max(0.0, getattr(self, attr) - dt))

        if self.dead:
            self.vx = 0.0
            self.dead_t += dt
        else:
            left = keys[pygame.K_a] or keys[pygame.K_LEFT]
            right = keys[pygame.K_d] or keys[pygame.K_RIGHT]
            jump = keys[pygame.K_w] or keys[pygame.K_UP] or keys[pygame.K_SPACE]
            shoot = keys[pygame.K_j] or keys[pygame.K_x]
            melee = keys[pygame.K_k] or keys[pygame.K_z]
            speed = PLAYER_SPEED * (1.35 if self.power > 0 else 1.0)

            if self.hurt_t <= 0:
                self.vx = (int(right) - int(left)) * speed
                if self.vx:
                    self.facing = 1 if self.vx > 0 else -1
                if jump and not self.jump_held:
                    self.jump_buf = 0.12
                if self.on_ground:
                    self.coyote = 0.08
                if self.jump_buf > 0 and self.coyote > 0:
                    self.vy = -PLAYER_JUMP
                    self.jumping = True
                    self.jump_buf = self.coyote = 0.0
                    audio.play("jump")
            if not jump and self.jumping and self.vy < -250:
                self.vy *= 0.5            # salto de altura variable
                self.jumping = False
            self.jump_held = jump

            mult = 2 if self.power > 0 else 1
            if shoot and self.shoot_cd <= 0 and self.ammo > 0:
                bullets.append(Bullet(self.hitbox.centerx + self.facing * 18, self.hitbox.centery - 6,
                                      self.facing, BULLET_DAMAGE * mult))
                self.ammo -= 1
                self.shoot_cd = 0.28
                self.attack_t = 0.2
                audio.play("shoot")
            if melee and self.melee_cd <= 0:
                self.melee_cd, self.melee_t, self.attack_t = 0.45, 0.15, 0.25
                self.melee_id += 1
                audio.play("melee")

        previous_x = self.x
        self.move(level, dt)
        self.clamp_x(level.width)
        moved_x = self.x - previous_x
        if self.on_ground:
            self.jumping = False

        # --- selección de animación ---
        if self.dead:
            self.anim.set("death")
        elif self.hurt_t > 0:
            self.anim.set("hurt")
        elif self.attack_t > 0:
            self.anim.set("shoot" if self.shoot_cd > 0.1 else "attack")
        elif not self.on_ground:
            self.anim.set("jump")
        elif abs(moved_x) > 0.1:
            self.anim.set("run" if self.power > 0 else "walk")
        else:
            self.anim.set("idle")
        self.anim.update(dt, moved_x)

    def melee_rect(self):
        if self.melee_t <= 0:
            return None
        r = pygame.Rect(0, 0, 36, self.hitbox.height - 6)
        r.centery = self.hitbox.centery
        if self.facing > 0:
            r.left = self.hitbox.right - 4
        else:
            r.right = self.hitbox.left + 4
        return r

    def take_damage(self, amount, from_x):
        if self.invuln > 0 or self.dead:
            return False
        self.hp = max(0, self.hp - amount)
        self.invuln, self.hurt_t = 1.0, 0.3
        self.vx = 220 if self.hitbox.centerx >= from_x else -220
        self.vy = -260
        return True

    def draw(self, surf, camx):
        if self.invuln > 0 and not self.dead and int(self.invuln * 16) % 2 == 0:
            return    # parpadeo mientras es invulnerable
        if self.power > 0:
            pygame.draw.circle(surf, (90, 170, 255),
                               (self.hitbox.centerx - camx, self.hitbox.centery), 30, 2)
        self.anim.draw(surf, self.hitbox, self.facing, camx)


# ======================================================================
# Bala
# ======================================================================
class Bullet:
    def __init__(self, x, y, direction, dmg):
        self.rect = pygame.Rect(0, 0, 12, 5)
        self.rect.center = (x, y)
        self.x = float(self.rect.x)
        self.dir, self.dmg = direction, dmg
        self.life = 1.2
        self.alive = True

    def update(self, dt, level):
        self.x += self.dir * BULLET_SPEED * dt
        self.rect.x = round(self.x)
        self.life -= dt
        if self.life <= 0 or any(self.rect.colliderect(r) for r in level.solids_near(self.rect)):
            self.alive = False

    def draw(self, surf, camx):
        pygame.draw.rect(surf, (255, 230, 90), self.rect.move(-camx, 0), border_radius=2)
        pygame.draw.rect(surf, (255, 255, 255), self.rect.inflate(-6, -2).move(-camx, 0))


# ======================================================================
# Objetos recolectables
# ======================================================================
_item_surfaces = {}


def item_surface(kind):
    if kind in _item_surfaces:
        return _item_surfaces[kind]
    s = pygame.Surface((26, 26), pygame.SRCALPHA)
    if kind == "health":
        pygame.draw.rect(s, (245, 245, 245), (2, 2, 22, 22), border_radius=4)
        pygame.draw.rect(s, (210, 40, 40), (10, 5, 6, 16))
        pygame.draw.rect(s, (210, 40, 40), (5, 10, 16, 6))
    elif kind == "ammo":
        chest_path = os.path.join(os.path.dirname(__file__), "assets", "sprites", "chests.png")
        atlas = pygame.image.load(chest_path)
        tile = atlas.subsurface(pygame.Rect(0, 9 * 16, 48, 16)).copy()
        chest = tile.subsurface(tile.get_bounding_rect()).copy()
        chest = pygame.transform.smoothscale(chest, (26, 14))
        s.blit(chest, (0, 12))
    elif kind == "key":
        pygame.draw.circle(s, (255, 205, 40), (8, 9), 6, 3)
        pygame.draw.rect(s, (255, 205, 40), (12, 8, 12, 3))
        pygame.draw.rect(s, (255, 205, 40), (19, 11, 3, 5))
        pygame.draw.rect(s, (255, 205, 40), (14, 11, 3, 4))
    else:  # power
        pygame.draw.circle(s, (60, 130, 255), (13, 13), 12)
        pygame.draw.polygon(s, (255, 255, 120), [(15, 3), (7, 15), (13, 15), (11, 23), (20, 10), (14, 10)])
    _item_surfaces[kind] = s
    return s


class Item:
    def __init__(self, kind, center):
        self.kind = kind
        self.rect = pygame.Rect(0, 0, 26, 26)
        self.rect.center = center
        self.t = (center[0] % 7) * 0.4

    def update(self, dt):
        self.t += dt

    def draw(self, surf, camx):
        off = math.sin(self.t * 4) * 3
        surf.blit(item_surface(self.kind), (self.rect.x - camx, self.rect.y + off))


# ======================================================================
# Enemigos
# ======================================================================
#   behavior: "ab"  -> Patrulla A <-> B
#             "wp"  -> Patrulla por waypoints (ruta dibujada en Tiled)
#             "fsm" -> Máquina de estados PATROL / CHASE / RETURN
ENEMY_DEFS = {
    "slime":    dict(behavior="ab",  hp=30,  speed=50,  hitbox=(28, 22), dmg=10, score=100, flying=False, scale=1.0),
    "orc":      dict(behavior="ab",  hp=60,  speed=70,  hitbox=(30, 40), dmg=15, score=200, flying=False, scale=1.0),
    "bat":      dict(behavior="wp",  hp=20,  speed=95,  hitbox=(28, 20), dmg=10, score=150, flying=True,  scale=1.0),
    "skeleton": dict(behavior="fsm", hp=50,  speed=60,  hitbox=(24, 40), dmg=15, score=250, flying=False, scale=1.0,
                     chase=125, detect=200, lose=320),
    "mushroom": dict(behavior="ab", hp=35, speed=55, hitbox=(24, 30), dmg=10, score=125, flying=False, scale=1.0),
    "demon":    dict(behavior="fsm", hp=150, speed=80,  hitbox=(34, 52), dmg=25, score=1000, flying=False, scale=1.3,
                     chase=150, detect=260, lose=380),
}


class Enemy(Body):
    def __init__(self, kind, obj, level):
        d = ENEMY_DEFS[kind]
        props = obj.properties or {}
        self.kind = kind
        self.behavior = d["behavior"]
        self.flying = d["flying"]
        self.max_hp = self.hp = d["hp"]
        self.dmg, self.score = d["dmg"], d["score"]
        self.speed = float(props.get("speed", d["speed"]))
        midbottom = (obj.x + obj.width / 2, obj.y + obj.height)

        self.route, self.wp = None, 1
        if self.behavior == "wp":
            self.route = level.routes.get(props.get("route", ""), [])
            if self.route:
                midbottom = (self.route[0][0], self.route[0][1] + d["hitbox"][1] // 2)
        super().__init__(d["hitbox"], midbottom)

        anim_name = "slime_green" if kind == "slime" else kind
        self.anim = Animator(anim_name, d["scale"])
        self.dir = 1
        self.home_x = self.hitbox.centerx
        half = float(props.get("dist", 128)) / 2
        self.left, self.right = self.home_x - half, self.home_x + half
        self.chase_speed = d.get("chase", self.speed)
        self.detect, self.lose = d.get("detect", 0), d.get("lose", 0)
        self.state = "patrol"          # estado de la máquina de estados
        self.hurt_t = self.attack_t = self.cd = 0.0
        self.last_melee = -1
        self.fell = False

    # ---------------- IA ----------------
    def ledge_ahead(self, level):
        if not self.on_ground:
            return False
        fx = self.hitbox.right + 4 if self.dir > 0 else self.hitbox.left - 4
        return not level.is_solid_px(fx, self.hitbox.bottom + 4)

    def ai_ab(self, level):
        """Patrulla A <-> B: da la vuelta en los extremos, muros y bordes."""
        if self.hitbox.centerx <= self.left:
            self.dir = 1
        elif self.hitbox.centerx >= self.right:
            self.dir = -1
        if self.blocked_x or self.ledge_ahead(level):
            self.dir *= -1
            self.hitbox.x += self.dir * 2
            self.sync()
        self.vx = self.dir * self.speed

    def ai_wp(self, level):
        """Patrulla por waypoints: vuela hacia el siguiente punto de la ruta."""
        if not self.route:
            self.vx = self.dir * self.speed
            return
        tx, ty = self.route[self.wp % len(self.route)]
        cx, cy = self.hitbox.center
        dx, dy = tx - cx, ty - cy
        dist = math.hypot(dx, dy)
        if dist < 8:
            self.wp = (self.wp + 1) % len(self.route)
            return
        self.vx = dx / dist * self.speed
        self.vy = dy / dist * self.speed
        if abs(dx) > 2:
            self.dir = 1 if dx > 0 else -1

    def ai_fsm(self, level, player):
        """Máquina de estados: PATROL -> CHASE al detectar -> RETURN a casa."""
        cx, cy = self.hitbox.center
        px, py = player.hitbox.center
        dist = math.hypot(px - cx, py - cy)

        if self.state == "patrol":
            if not player.dead and dist < self.detect:
                self.state = "chase"
            else:
                self.ai_ab(level)
                return
        if self.state == "chase":
            if player.dead or dist > self.lose:
                self.state = "return"
            else:
                self.dir = 1 if px > cx else -1
                self.vx = self.dir * self.chase_speed
                if self.ledge_ahead(level) and not self.on_ground is False:
                    pass
                if self.blocked_x:
                    # intenta saltar el obstáculo
                    if self.on_ground:
                        self.vy = -PLAYER_JUMP * 0.8
                return
        # return
        if abs(cx - self.home_x) < 12:
            self.state = "patrol"
            self.vx = 0.0
        else:
            self.dir = 1 if self.home_x > cx else -1
            self.vx = self.dir * self.speed
            if self.blocked_x and self.on_ground:
                self.vy = -PLAYER_JUMP * 0.8

    def update(self, dt, level, player):
        for attr in ("hurt_t", "attack_t", "cd"):
            setattr(self, attr, max(0.0, getattr(self, attr) - dt))

        if self.behavior == "ab":
            self.ai_ab(level)
        elif self.behavior == "wp":
            self.ai_wp(level)
        else:
            self.ai_fsm(level, player)

        if self.flying:
            # los voladores no caen: se mueven libres y no colisionan con tiles
            self.x += self.vx * dt
            self.y += self.vy * dt
            self.hitbox.x, self.hitbox.y = round(self.x), round(self.y)
            if self.hitbox.left < 0 or self.hitbox.right > level.width:
                self.vx *= -1
                self.dir *= -1
                self.hitbox.x = max(0, min(level.width - self.hitbox.width, self.hitbox.x))
                self.sync()
        else:
            self.move(level, dt)
            self.clamp_x(level.width)
            if self.hitbox.top > level.height + 200:
                self.fell = True

        if self.vx:
            self.facing = 1 if self.vx > 0 else -1

        # --- animación ---
        if self.hurt_t > 0:
            self.anim.set("hurt")
        elif self.attack_t > 0:
            self.anim.set("attack")
        elif abs(self.vx) > 5 or (self.flying and (abs(self.vx) > 5 or abs(self.vy) > 5)):
            self.anim.set("walk")
        else:
            self.anim.set("idle")
        self.anim.update(dt)

    def take_damage(self, dmg, direction=0):
        """Devuelve True si muere."""
        self.hp -= dmg
        self.hurt_t = 0.25
        if direction:
            self.hitbox.x += direction * 6
            self.sync()
        if self.hp <= 0:
            return True
        return False

    def draw(self, surf, camx):
        if self.hurt_t > 0 and int(self.hurt_t * 20) % 2 == 0:
            return
        self.anim.draw(surf, self.hitbox, self.facing, camx)
        # barra de vida si está herido
        if self.hp < self.max_hp:
            r = self.hitbox.move(-camx, 0)
            w = r.width
            pygame.draw.rect(surf, (40, 40, 40), (r.left, r.top - 8, w, 4))
            pygame.draw.rect(surf, (220, 60, 60),
                             (r.left, r.top - 8, int(w * max(0, self.hp) / self.max_hp), 4))
