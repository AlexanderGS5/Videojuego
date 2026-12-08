"""Gestor de audio: música por nivel y efectos de sonido."""
import os
import pygame
from settings import SOUNDS_DIR


class Audio:
    def __init__(self):
        self.enabled = False
        self.volume = 0.6
        self.sfx = {}
        self.current = None
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(22050, -16, 1, 512)
            self.enabled = True
        except pygame.error:
            print("Aviso: no hay dispositivo de audio, el juego corre sin sonido.")
            return
        for name in os.listdir(SOUNDS_DIR):
            if name.endswith(".wav") and not name.startswith("music_"):
                self.sfx[name[:-4]] = pygame.mixer.Sound(os.path.join(SOUNDS_DIR, name))
        self.set_volume(self.volume)

    def play(self, name):
        if self.enabled and name in self.sfx:
            self.sfx[name].play()

    def music(self, filename):
        if not self.enabled or filename == self.current:
            return
        try:
            pygame.mixer.music.load(os.path.join(SOUNDS_DIR, filename))
            pygame.mixer.music.play(-1)
            self.current = filename
        except pygame.error:
            self.current = None

    def stop_music(self):
        if self.enabled:
            pygame.mixer.music.stop()
        self.current = None

    def set_volume(self, value):
        self.volume = max(0.0, min(1.0, round(value, 2)))
        if not self.enabled:
            return
        for snd in self.sfx.values():
            snd.set_volume(self.volume)
        pygame.mixer.music.set_volume(self.volume * 0.5)
