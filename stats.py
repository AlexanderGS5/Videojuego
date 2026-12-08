"""Clase de estado global: vidas, muertes, enemigos restantes, puntaje, tiempo y nivel."""
from settings import NUM_LEVELS, START_LIVES


class GameStats:
    def __init__(self):
        self.reset()

    def reset(self):
        self.lives = START_LIVES
        self.deaths = 0
        self.enemies_remaining = 0
        self.enemies_killed = 0
        self.score = 0
        self.time = 0.0
        self.level = 1

    def time_text(self):
        minutes, seconds = divmod(int(self.time), 60)
        return f"{minutes:02d}:{seconds:02d}"

    def rows(self):
        """Filas (etiqueta, valor) para el tablero de estadísticas."""
        return [
            ("Nivel actual", f"{self.level} / {NUM_LEVELS}"),
            ("Vidas", str(self.lives)),
            ("Muertes", str(self.deaths)),
            ("Enemigos restantes", str(self.enemies_remaining)),
            ("Enemigos eliminados", str(self.enemies_killed)),
            ("Puntaje", str(self.score)),
            ("Tiempo", self.time_text()),
        ]
