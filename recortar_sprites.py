"""Recorta WarriorWoman-Sheet.png en frames individuales -> assets/player/.
Ejecutar UNA vez:  python recortar_sprites.py
"""
import os
import pygame

SRC = os.path.join("assets", "sprites", "WarriorWoman-Sheet.png")
DST = os.path.join("assets", "player")

FRAME_W, FRAME_H = 80, 64
COLS, ROWS = 16, 25

# (nombre_estado, fila, frames_a_usar)  -- filas de arriba a abajo, base 0
ROWS_MAP = [
    ("idle",    0,  8),
    ("walk",    1,  8),
    ("run",     2,  8),
    ("jump",    20, 6),
    ("attack",  8,  10),
    ("shoot",   12, 16),
    ("hurt",    22, 2),
    ("death",   23, 7),
]


def bbox_alpha(surf):
    """Caja del contenido no transparente, o None si el frame está vacío."""
    return surf.get_bounding_rect(min_alpha=10)


def main():
    pygame.init()
    pygame.display.set_mode((1, 1), pygame.HIDDEN)

    if not os.path.exists(SRC):
        raise SystemExit(f"No existe {SRC}. Revisa la ruta y el nombre del archivo.")

    sheet = pygame.image.load(SRC).convert_alpha()
    W, H = sheet.get_size()
    print(f"Hoja: {W}x{H}")

    esperado_w, esperado_h = FRAME_W * COLS, FRAME_H * ROWS
    if W != esperado_w or H <= FRAME_H * (ROWS - 1) or H > esperado_h:
        print(f"  ! Ojo: esperaba {esperado_w}x{esperado_h}. Ajusta FRAME_W/FRAME_H/COLS/ROWS.")

    os.makedirs(DST, exist_ok=True)
    total = 0

    for name, row, frames in ROWS_MAP:
        if row >= ROWS:
            print(f"  ! sin fila para '{name}' (fila {row})")
            continue
        guardados = 0
        for col in range(min(frames, COLS)):
            rect = pygame.Rect(col * FRAME_W, row * FRAME_H, FRAME_W, FRAME_H)
            if rect.bottom > H:
                rect.height = H - rect.top
            if rect.height <= 0 or rect.right > W:
                continue
            piece = sheet.subsurface(rect).copy()
            box = bbox_alpha(piece)
            if box is None:
                continue
            frame = piece.subsurface(box).copy()
            pygame.image.save(frame, os.path.join(DST, f"{name}_{guardados:02d}.png"))
            guardados += 1
            total += 1
        aviso = "" if guardados == frames else f"  (esperaba {frames})"
        print(f"  {name:8s}: {guardados} frames{aviso}")

    print(f"Listo: {total} frames guardados en {DST}")


if __name__ == "__main__":
    main()
