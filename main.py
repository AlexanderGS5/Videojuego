"""FORTALEZA OSCURA - proyecto final de Creación de Videojuegos (pygame).

Ejecutar:  python main.py
"""
import random
import sys

import pygame

from settings import *
from animaciones import Animator
from assets_gen import ensure_assets
from audio import Audio
from entities import Bullet, Enemy, Item, Player
from level import Level
from stats import GameStats
from ui import UI


class Game:
    def __init__(self, screen):
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.audio = Audio()
        self.ui = UI()
        self.stats = GameStats()
        self.state = "menu"          # menu | character_select | playing | paused | level_done | gameover | victory
        self.running = True
        self.menu_t = 0.0
        self.character_name = DEFAULT_PLAYER_CHARACTER
        self.selected_character = next(
            i for i, (name, _, _) in enumerate(PLAYER_CHARACTERS)
            if name == DEFAULT_PLAYER_CHARACTER)
        self.character_previews = [
            Animator(sheet, scale=1.5) for _, _, sheet in PLAYER_CHARACTERS]
        self.level = None
        self.dead_enemies = []
        self.audio.music("music_menu.wav")

    # ------------------------------------------------------------------
    # Flujo de niveles
    # ------------------------------------------------------------------
    def new_game(self, character_name):
        self.character_name = character_name
        self.stats.reset()
        self.start_level(1, PLAYER_MAX_HP, START_AMMO)
        self.state = "playing"

    def start_level(self, number, hp, ammo):
        self.stats.level = number
        self.level = Level(number)
        self.dead_enemies = []
        self.start_ammo = ammo
        self.player = Player(self.level.player_start, hp, ammo, self.character_name)
        self.enemies = [Enemy(kind, obj, self.level) for kind, obj in self.level.enemy_objs]
        self.items = [Item(kind, center) for kind, center in self.level.items]
        self.bullets = []
        self.stats.enemies_remaining = len(self.enemies)
        self.cam_x = 0.0
        self.banner_t = 2.5
        self.flash_t, self.flash_text = 0.0, ""
        self.respawn_t = 0.0
        self.done_t = 0.0
        self.audio.music(self.level.music)

    def complete_level(self):
        self.audio.play("level_clear")
        self.stats.score += 500
        self.state = "level_done"
        self.done_t = 2.0

    def next_level(self):
        if self.stats.level >= NUM_LEVELS:
            self.state = "victory"
            self.audio.stop_music()
            self.audio.play("victory")
        else:
            hp = min(PLAYER_MAX_HP, self.player.hp + 30)
            self.start_level(self.stats.level + 1, hp, self.player.ammo)
            self.state = "playing"

    def kill_player(self):
        p = self.player
        if p.dead:
            return
        p.dead, p.hp, p.keys, p.power = True, 0, 0, 0.0
        p.vy = -300
        self.stats.deaths += 1
        self.stats.lives -= 1
        self.respawn_t = 1.3
        self.audio.play("die")

    def respawn(self):
        if self.stats.lives <= 0:
            self.state = "gameover"
            self.audio.stop_music()
            self.audio.play("gameover")
        else:  # reaparece al inicio del nivel (los enemigos y objetos se reinician)
            self.start_level(self.stats.level, PLAYER_MAX_HP, max(self.start_ammo, 10))
            self.banner_t = 1.2

    # ------------------------------------------------------------------
    # Eventos
    # ------------------------------------------------------------------
    def handle_event(self, e):
        if e.type == pygame.QUIT:
            self.running = False
        if e.type != pygame.KEYDOWN:
            return
        if self.state == "menu":
            if e.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self.state = "character_select"
            elif e.key == pygame.K_ESCAPE:
                self.running = False
        elif self.state == "character_select":
            if e.key in (pygame.K_LEFT, pygame.K_a):
                self.selected_character = (self.selected_character - 1) % len(PLAYER_CHARACTERS)
            elif e.key in (pygame.K_RIGHT, pygame.K_d):
                self.selected_character = (self.selected_character + 1) % len(PLAYER_CHARACTERS)
            elif e.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                name = PLAYER_CHARACTERS[self.selected_character][0]
                self.new_game(name)
            elif e.key == pygame.K_ESCAPE:
                self.state = "menu"
        elif self.state == "playing":
            if e.key in (pygame.K_ESCAPE, pygame.K_p):
                self.state = "paused"
        elif self.state == "paused":
            if e.key in (pygame.K_ESCAPE, pygame.K_p, pygame.K_RETURN):
                self.state = "playing"
            elif e.key == pygame.K_LEFT:
                self.audio.set_volume(self.audio.volume - 0.1)
            elif e.key == pygame.K_RIGHT:
                self.audio.set_volume(self.audio.volume + 0.1)
            elif e.key == pygame.K_q:
                self.go_menu()
        elif self.state in ("gameover", "victory"):
            if e.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self.go_menu()
            elif e.key == pygame.K_ESCAPE:
                self.running = False

    def go_menu(self):
        self.state = "menu"
        self.audio.music("music_menu.wav")

    # ------------------------------------------------------------------
    # Actualización
    # ------------------------------------------------------------------
    def update(self, dt):
        remaining = []
        for enemy, time_left in self.dead_enemies:
            enemy.anim.update(dt)
            time_left -= dt
            if time_left > 0:
                remaining.append((enemy, time_left))
        self.dead_enemies = remaining

        if self.state in ("menu", "character_select"):
            self.menu_t += dt
            for anim in self.character_previews:
                anim.update(dt)
        elif self.state == "playing":
            self.update_playing(dt)
        elif self.state == "level_done":
            self.done_t -= dt
            if self.done_t <= 0:
                self.next_level()

    def hit_enemy(self, enemy, dmg, direction):
        self.audio.play("hit")
        if enemy.take_damage(dmg, direction):
            self.kill_enemy(enemy)

    def kill_enemy(self, enemy, score=True):
        if enemy not in self.enemies:
            return
        self.enemies.remove(enemy)
        self.stats.enemies_remaining -= 1
        if enemy.kind in ("bat", "orc", "skeleton", "mushroom", "demon"):
            enemy.anim.set("death")
            death_frames = len(enemy.anim.data["death"][0])
            death_speed = enemy.anim.SPEED["death"]
            self.dead_enemies.append((enemy, death_frames / death_speed))
        if score:
            self.stats.enemies_killed += 1
            self.stats.score += enemy.score
            self.audio.play("enemy_die")
            if random.random() < 0.3:    # a veces suelta un objeto
                kind = random.choice(("ammo", "ammo", "health"))
                self.items.append(Item(kind, enemy.hitbox.center))

    def collect(self, item):
        p = self.player
        if item.kind == "health":
            if p.hp >= PLAYER_MAX_HP:
                return
            p.hp = min(PLAYER_MAX_HP, p.hp + 35)
        elif item.kind == "ammo":
            if p.ammo >= MAX_AMMO:
                return
            p.ammo = min(MAX_AMMO, p.ammo + 8)
        elif item.kind == "key":
            p.keys += 1
        elif item.kind == "power":
            p.power = POWER_TIME
        self.stats.score += 25
        self.audio.play("powerup" if item.kind == "power" else "pickup")
        self.items.remove(item)

    def flash(self, text):
        self.flash_text, self.flash_t = text, 2.0

    def update_playing(self, dt):
        st, p, lv = self.stats, self.player, self.level
        st.time += dt
        self.banner_t = max(0.0, self.banner_t - dt)
        self.flash_t = max(0.0, self.flash_t - dt)

        p.update(dt, pygame.key.get_pressed(), lv, self.bullets, self.audio)

        if p.dead:
            self.respawn_t -= dt
            if self.respawn_t <= 0:
                self.respawn()
            return
        if p.hitbox.top > lv.height + 60:            # cayó al vacío
            self.kill_player()
            return

        # --- balas ---
        for b in self.bullets:
            b.update(dt, lv)
            if not b.alive:
                continue
            for en in self.enemies:
                if b.rect.colliderect(en.hitbox):
                    b.alive = False
                    self.hit_enemy(en, b.dmg, b.dir)
                    break
        self.bullets = [b for b in self.bullets if b.alive]

        # --- golpe cuerpo a cuerpo ---
        mr = p.melee_rect()
        if mr:
            for en in list(self.enemies):
                if en.last_melee != p.melee_id and mr.colliderect(en.hitbox):
                    en.last_melee = p.melee_id
                    self.hit_enemy(en, MELEE_DAMAGE * (2 if p.power > 0 else 1), p.facing)

        # --- enemigos: IA + daño al jugador ---
        for en in list(self.enemies):
            en.update(dt, lv, p)
            if en.fell:
                self.kill_enemy(en, score=False)
                continue
            if en.hitbox.colliderect(p.hitbox) and en.cd <= 0:
                if p.take_damage(en.dmg, en.hitbox.centerx):
                    en.cd, en.attack_t = 0.9, 0.35
                    self.audio.play("hurt")
                    if p.hp <= 0:
                        self.kill_player()
                        return

        # --- objetos, puertas y meta ---
        for it in list(self.items):
            it.update(dt)
            if it.rect.colliderect(p.hitbox):
                self.collect(it)
        for d in lv.doors:
            if not d.open and d.rect.inflate(10, 0).colliderect(p.hitbox):
                if p.keys > 0:
                    d.open = True
                    p.keys -= 1
                    st.score += 100
                    self.audio.play("door")
                else:
                    self.flash("La puerta está cerrada: necesitas una llave")
        if lv.goal and p.hitbox.colliderect(lv.goal):
            if lv.requires_clear and st.enemies_remaining > 0:
                self.flash("¡Elimina a todos los enemigos para activar la meta!")
            else:
                self.complete_level()

        # --- cámara que sigue al jugador ---
        target = p.hitbox.centerx - WIDTH / 2
        self.cam_x += (max(0, min(lv.width - WIDTH, target)) - self.cam_x) * min(1.0, dt * 8)

    # ------------------------------------------------------------------
    # Dibujo
    # ------------------------------------------------------------------
    def draw_world(self):
        lv, cam = self.level, int(self.cam_x)
        self.screen.fill(lv.sky_top)
        for layer, parallax in lv.background_layers:
            self.screen.blit(layer, (-int(self.cam_x * parallax), 0))
        lv.draw_decorations(self.screen, cam)
        self.screen.blit(lv.image, (0, 0), pygame.Rect(cam, 0, WIDTH, HEIGHT))
        for d in lv.doors:
            if not d.open:
                r = d.rect.move(-cam, 0)
                pygame.draw.rect(self.screen, (110, 70, 35), r)
                for y in range(r.top, r.bottom, 16):
                    pygame.draw.line(self.screen, (70, 42, 20), (r.left, y), (r.right, y), 2)
                pygame.draw.rect(self.screen, (50, 30, 15), r, 2)
                pygame.draw.circle(self.screen, (255, 205, 40), (r.centerx, r.centery), 6)
        if lv.goal:
            active = not (lv.requires_clear and self.stats.enemies_remaining > 0)
            portal = lv.draw_goal_portal(self.screen, cam, active)
            if portal and portal.colliderect(self.screen.get_rect()):
                color = (120, 255, 170) if active else (255, 130, 140)
                status = "ABIERTO" if active else "CERRADO"
                self.ui.text(self.screen, status, self.ui.small, color,
                             (portal.centerx, portal.top - 14), center=True)
        for it in self.items:
            it.draw(self.screen, cam)
        for en in self.enemies:
            en.draw(self.screen, cam)
        for en, _ in self.dead_enemies:
            en.anim.draw(self.screen, en.hitbox, en.facing, cam)
        for b in self.bullets:
            b.draw(self.screen, cam)
        self.player.draw(self.screen, cam)
        lv.draw_snow(self.screen)

    def draw(self):
        if self.state == "menu":
            self.ui.menu(self.screen, self.menu_t, self.character_previews, PLAYER_CHARACTERS)
            return
        if self.state == "character_select":
            self.ui.character_select(
                self.screen, self.selected_character, PLAYER_CHARACTERS,
                self.character_previews, self.menu_t)
            return
        self.draw_world()
        self.ui.hud(self.screen, self.stats, self.player)

        if self.state == "playing":
            hint = ""
            for rect, text in self.level.hints:
                if rect.colliderect(self.player.hitbox):
                    hint = text
            if self.flash_t > 0:
                hint = self.flash_text
            if hint:
                self.ui.hint(self.screen, hint)
            if self.banner_t > 0:
                self.ui.banner(self.screen, f"Nivel {self.stats.level}", self.level.title)
            if self.player.dead:
                self.ui.text(self.screen, "¡Has caído!", self.ui.big, (255, 90, 90),
                             (WIDTH // 2, 200), center=True)
        elif self.state == "level_done":
            self.ui.banner(self.screen, "¡Nivel completado!", "+500 puntos")
        elif self.state == "paused":
            self.ui.scoreboard(self.screen, self.stats, "PAUSA", (120, 190, 255),
                               "P / ESC continuar   ·   Q menú principal",
                               extra="Flechas izquierda / derecha: ajustar volumen",
                               volume=self.audio.volume)
        elif self.state == "gameover":
            self.ui.scoreboard(self.screen, self.stats, "GAME OVER", (255, 80, 80),
                               "ENTER para volver al menú")
        elif self.state == "victory":
            self.ui.scoreboard(self.screen, self.stats, "¡VICTORIA!", (255, 215, 80),
                               "ENTER para volver al menú", extra="¡Escapaste de la Fortaleza Oscura!")

    # ------------------------------------------------------------------
    def run(self):
        while self.running:
            dt = min(self.clock.tick(FPS) / 1000.0, 1 / 30)
            for event in pygame.event.get():
                self.handle_event(event)
            self.update(dt)
            self.draw()
            pygame.display.flip()


def main():
    pygame.mixer.pre_init(22050, -16, 1, 512)
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(GAME_TITLE)
    ensure_assets()
    Game(screen).run()
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
