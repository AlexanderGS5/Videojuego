"""Interfaz: HUD, menú principal y tablero de estadísticas."""
import math
import os

import pygame

from settings import *


class UI:
    def __init__(self):
        self.big = pygame.font.Font(None, 88)
        self.mid = pygame.font.Font(None, 40)
        self.small = pygame.font.Font(None, 26)
        self.menu_title = pygame.font.Font(None, 78)
        self.control_font = pygame.font.Font(None, 19)
        self.tag_font = pygame.font.Font(None, 21)
        self.caption_font = pygame.font.Font(None, 22)
        self.menu_layers = []
        self.panel_cache = {}
        self.menu_shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        self.menu_shade.fill((5, 8, 18, 155))
        for filename in ("approach_background.png", "approach_mist.png"):
            path = os.path.join(CAVE_DIR, filename)
            image = pygame.image.load(path).convert_alpha()
            self.menu_layers.append(pygame.transform.smoothscale(image, (WIDTH, HEIGHT)))

    def text(self, surf, txt, font, color, pos, center=False, shadow=True):
        img = font.render(txt, True, color)
        rect = img.get_rect(center=pos) if center else img.get_rect(topleft=pos)
        if shadow:
            surf.blit(font.render(txt, True, (0, 0, 0)), rect.move(2, 2))
        surf.blit(img, rect)
        return rect

    # ------------------------------------------------------------------
    def hud(self, surf, stats, player):
        bar = pygame.Surface((WIDTH, 38), pygame.SRCALPHA)
        bar.fill((0, 0, 0, 150))
        surf.blit(bar, (0, 0))
        # barra de vida
        pygame.draw.rect(surf, (70, 20, 20), (10, 11, 110, 16))
        ratio = max(0, player.hp) / PLAYER_MAX_HP
        color = (80, 210, 90) if ratio > 0.5 else (230, 190, 50) if ratio > 0.25 else (230, 60, 50)
        pygame.draw.rect(surf, color, (10, 11, int(110 * ratio), 16))
        pygame.draw.rect(surf, (255, 255, 255), (10, 11, 110, 16), 1)
        x = 135
        items = [
            (f"Personaje: {player.name}", (160, 220, 255)),
            (f"Vidas: {stats.lives}", (255, 120, 120)),
            (f"Munición: {player.ammo}", (255, 215, 90)),
            (f"Llaves: {player.keys}", (255, 205, 40)),
            (f"Puntaje: {stats.score}", (255, 255, 255)),
            (f"Enemigos: {stats.enemies_remaining}", (255, 150, 90)),
            (f"Nivel: {stats.level}/{NUM_LEVELS}", (160, 220, 255)),
            (f"Tiempo: {stats.time_text()}", (255, 255, 255)),
        ]
        for label, col in items:
            r = self.text(surf, label, self.small, col, (x, 11))
            x = r.right + 18
        if player.power > 0:
            self.text(surf, f"POWER {player.power:0.0f}s", self.small, (110, 190, 255), (10, 44))

    def hint(self, surf, message):
        img = self.small.render(message, True, (255, 255, 255))
        box = img.get_rect(center=(WIDTH // 2, HEIGHT - 48)).inflate(30, 16)
        bg = pygame.Surface(box.size, pygame.SRCALPHA)
        bg.fill((0, 0, 0, 170))
        surf.blit(bg, box)
        surf.blit(img, img.get_rect(center=box.center))

    def banner(self, surf, line1, line2):
        self.text(surf, line1, self.big, (255, 255, 255), (WIDTH // 2, 170), center=True)
        self.text(surf, line2, self.mid, (255, 220, 140), (WIDTH // 2, 230), center=True)

    # ------------------------------------------------------------------
    def _draw_menu_background(self, surf, t):
        surf.fill((9, 12, 21))
        surf.blit(self.menu_layers[0], (0, 0))
        mist = self.menu_layers[1]
        mist.set_alpha(78 + int(12 * (1 + math.sin(t * 0.6))))
        surf.blit(mist, (0, 0))
        surf.blit(self.menu_shade, (0, 0))
        pygame.draw.rect(surf, (160, 126, 78), (14, 14, WIDTH - 28, HEIGHT - 28), 1)

    def _draw_panel(self, surf, rect, fill, border):
        pygame.draw.rect(surf, (4, 6, 12), rect.move(0, 6), border_radius=18)
        key = (rect.size, fill, border)
        panel = self.panel_cache.get(key)
        if panel is None:
            panel = pygame.Surface(rect.size, pygame.SRCALPHA)
            panel.fill(fill)
            pygame.draw.rect(panel, border, panel.get_rect(), 2, border_radius=18)
            pygame.draw.rect(panel, (255, 220, 150, 45), panel.get_rect().inflate(-12, -12),
                             1, border_radius=14)
            self.panel_cache[key] = panel
        surf.blit(panel, rect)

    # ------------------------------------------------------------------
    def scoreboard(self, surf, stats, title, color, footer, extra=None, volume=None):
        """Tablero de estadísticas (pausa, game over y victoria)."""
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((4, 7, 16, 190))
        surf.blit(overlay, (0, 0))
        panel = pygame.Rect(0, 0, 600, 470)
        panel.center = (WIDTH // 2, HEIGHT // 2)
        self._draw_panel(surf, panel, (18, 22, 35, 245), (170, 135, 85))
        pygame.draw.rect(surf, (31, 35, 52), (panel.left + 2, panel.top + 2, panel.width - 4, 82),
                         border_top_left_radius=16, border_top_right_radius=16)
        pygame.draw.line(surf, color, (panel.left + 34, panel.top + 82),
                         (panel.right - 34, panel.top + 82), 2)
        self.text(surf, title, self.big, color, (panel.centerx, panel.top + 42), center=True)
        section = "AVENTURA DETENIDA" if volume is not None else "RESUMEN DE LA AVENTURA"
        self.text(surf, section, self.small, (190, 185, 164),
                  (panel.centerx, panel.top + 101), center=True)
        y = panel.top + 126
        for label, value in stats.rows():
            self.text(surf, label, self.small, (203, 208, 221), (panel.left + 48, y + 3))
            img = self.mid.render(value, True, (246, 226, 184))
            surf.blit(img, (panel.right - 48 - img.get_width(), y - 2))
            pygame.draw.line(surf, (61, 65, 78), (panel.left + 42, y + 30),
                             (panel.right - 42, y + 30))
            y += 35
        if volume is not None:
            self.text(surf, f"VOLUMEN  {int(round(volume * 100))}%", self.small,
                      (221, 204, 165), (panel.centerx, panel.bottom - 76), center=True)
            bar = pygame.Rect(panel.centerx - 110, panel.bottom - 59, 220, 8)
            pygame.draw.rect(surf, (53, 57, 69), bar, border_radius=4)
            fill = bar.copy()
            fill.width = int(bar.width * max(0.0, min(1.0, volume)))
            pygame.draw.rect(surf, color, fill, border_radius=4)
            if extra:
                self.text(surf, extra, self.small, (174, 185, 203),
                          (panel.centerx, panel.bottom - 46), center=True)
        elif extra:
            self.text(surf, extra, self.small, (180, 210, 230),
                      (panel.centerx, panel.bottom - 57), center=True)
        self.text(surf, footer, self.small, (226, 219, 202),
                  (panel.centerx, panel.bottom - 22), center=True)

    # ------------------------------------------------------------------
    def menu(self, surf, t, previews, characters):
        self._draw_menu_background(surf, t)
        panel = pygame.Rect(56, 56, 690, 432)
        self._draw_panel(surf, panel, (15, 20, 32, 235), (172, 132, 75))
        self.text(surf, "UNA AVENTURA DE FANTASÍA OSCURA", self.small,
                  (223, 190, 123), (96, 93))
        self.text(surf, GAME_TITLE, self.menu_title, (255, 218, 150), (94, 126))
        self.text(surf, "Cruza cinco niveles, enfréntate a sus criaturas",
                  self.small, (218, 223, 231), (98, 212))
        self.text(surf, "y derrota al Demonio para escapar.", self.small,
                  (218, 223, 231), (98, 240))

        start = pygame.Rect(96, 293, 490, 62)
        pulse = 165 + int(45 * (1 + math.sin(t * 2.6)))
        pygame.draw.rect(surf, (35, 34, 34), start, border_radius=12)
        pygame.draw.rect(surf, (pulse, int(pulse * 0.79), 105), start, 2, border_radius=12)
        self.text(surf, "ENTER   COMENZAR", self.mid, (255, 231, 183),
                  start.center, center=True)

        controls = [
            ("A / D", "MOVER"),
            ("ESPACIO", "SALTAR"),
            ("J / X", "DISPARAR"),
            ("K / Z", "GOLPE"),
        ]
        control_w = 142
        for index, (keys, action) in enumerate(controls):
            x = 96 + index * (control_w + 8)
            badge = pygame.Rect(x, 379, control_w, 56)
            pygame.draw.rect(surf, (25, 30, 43), badge, border_radius=8)
            pygame.draw.rect(surf, (81, 87, 100), badge, 1, border_radius=8)
            self.text(surf, keys, self.small, (245, 214, 157),
                      (badge.centerx, badge.top + 17), center=True)
            self.text(surf, action, self.control_font, (183, 192, 206),
                      (badge.centerx, badge.top + 40), center=True)
        self.text(surf, "ESC   SALIR", self.small, (175, 181, 194), (98, 461))

        self.text(surf, "HÉROES DE LA FORTALEZA", self.small, (237, 210, 160),
                  (1000, 101), center=True)
        card_w, card_h, gap = 176, 286, 22
        left = (WIDTH + 690 - 2 * card_w - gap) // 2
        for index, (name, gender, _) in enumerate(characters):
            card = pygame.Rect(left + index * (card_w + gap), 137, card_w, card_h)
            chosen = index == (int(t / 4) % len(characters))
            border = (210, 169, 99) if chosen else (106, 112, 124)
            self._draw_panel(surf, card, (17, 23, 36, 220), border)
            self.text(surf, "GUERRERO" if gender == "Hombre" else "GUERRERA",
                      self.tag_font, (185, 192, 203),
                      (card.centerx, card.top + 28), center=True)
            preview_hitbox = pygame.Rect(card.centerx - 30, card.top + 66, 60, 92)
            previews[index].draw(surf, preview_hitbox, 1, 0)
            self.text(surf, name, self.mid, (255, 231, 188),
                      (card.centerx, card.top + 195), center=True)
            self.text(surf, gender, self.small, (183, 194, 210),
                      (card.centerx, card.top + 231), center=True)
        self.text(surf, "ELIGE A TU HÉROE EN LA SIGUIENTE PANTALLA",
                  self.caption_font, (201, 202, 205),
                  (WIDTH - 207, 450), center=True)

    def character_select(self, surf, selected, characters, previews, t=0.0):
        self._draw_menu_background(surf, t)
        panel = pygame.Rect(202, 34, 876, 476)
        self._draw_panel(surf, panel, (15, 20, 32, 235), (172, 132, 75))
        self.text(surf, "Elige tu personaje", self.big, (255, 190, 80),
                  (WIDTH // 2, 58), center=True)
        self.text(surf, "Selecciona con las flechas o A / D", self.small,
                  (220, 220, 240), (WIDTH // 2, 100), center=True)

        card_w, card_h, gap = 330, 310, 50
        left = (WIDTH - 2 * card_w - gap) // 2
        for index, (name, gender, _) in enumerate(characters):
            card = pygame.Rect(left + index * (card_w + gap), 125, card_w, card_h)
            chosen = index == selected
            border = (210, 169, 99) if chosen else (106, 112, 124)
            self._draw_panel(surf, card, (18, 25, 39, 238), border)

            preview_hitbox = pygame.Rect(card.centerx - 15, card.top + 105, 30, 46)
            previews[index].draw(surf, preview_hitbox, 1, 0)
            self.text(surf, name, self.mid, (255, 255, 255),
                      (card.centerx, card.top + 205), center=True)
            self.text(surf, gender, self.small, (175, 195, 225),
                      (card.centerx, card.top + 240), center=True)
            if chosen:
                self.text(surf, "Seleccionado", self.small, (255, 210, 100),
                          (card.centerx, card.bottom - 28), center=True)

        self.text(surf, "ENTER: jugar     ESC: volver", self.small,
              (220, 215, 203), (WIDTH // 2, panel.bottom - 24), center=True)
