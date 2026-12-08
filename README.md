# FORTALEZA OSCURA

Videojuego de plataformas en **pygame** (proyecto final de Creación de Videojuegos).
Cruza 5 niveles, esquiva o elimina enemigos, recoge llaves y municiones, y derrota al Demonio.

## Cómo ejecutarlo

```bash
pip install -r requirements.txt
python main.py
```

La primera vez genera sprites, sonidos y niveles de prueba en `assets/` (solo crea lo que falta,
nunca sobrescribe tus archivos). Para regenerar todo desde cero: `python assets_gen.py --force`.

## Controles

| Acción | Teclas |
|---|---|
| Moverse | A / D o flechas |
| Saltar | W, flecha arriba o Espacio (mantén para saltar más alto) |
| Disparar | J o X (gasta munición) |
| Golpe cuerpo a cuerpo | K o Z (gratis) |
| Pausa + estadísticas | P o ESC (flechas ← → cambian el volumen, Q vuelve al menú) |

## Estructura del código

| Archivo | Qué hace |
|---|---|
| `main.py` | Bucle principal, estados (menú, juego, pausa, game over, victoria), colisiones y flujo de niveles |
| `settings.py` | Constantes (tamaño de ventana, física, vidas, daño, rutas) |
| `stats.py` | `GameStats`: vidas, muertes, enemigos restantes, puntaje, tiempo y nivel |
| `level.py` | Carga los `.tmx` con **pytmx**: colisiones, objetos, puertas, waypoints, pistas |
| `entities.py` | `Player`, `Enemy` (3 patrullajes), `Bullet`, `Item`, animación por estado |
| `ui.py` | HUD, menú principal y tablero de estadísticas |
| `audio.py` | Música por nivel y efectos de sonido |
| `assets_gen.py` | Genera los recursos de prueba (tileset, sprites, WAV y niveles TMX) |

## Requisitos del proyecto

| Requisito | Dónde está |
|---|---|
| 5 niveles en Tiled + pytmx con transición | `assets/levels/level1..5.tmx`, `level.py`. Transición por meta (1, 3), eliminar enemigos (2, 4, 5) o puerta con llave (3) |
| Jugador con sprites animados por estado | `assets/sprites/player.png` (quieto, caminar, saltar, atacar/disparar, daño) |
| 5 enemigos con sprite propio | slime, orc, bat, skeleton, demon (`assets/sprites/*.png`), con los mismos 5 estados |
| 3 tipos de patrullaje | **A↔B**: slime y orc (`ai_ab`). **Waypoints**: bat, ruta dibujada en Tiled (`ai_waypoints`). **Máquina de estados** PATROL/CHASE/RETURN: skeleton y demon (`ai_fsm`) |
| Colisiones | Contra el escenario (`Body.move`), balas y golpes contra enemigos, enemigos contra el jugador (`main.py`) |
| Vidas y daño | Vida del jugador (100 HP) y de cada enemigo, 3 vidas, reaparición al inicio del nivel y game over |
| Clase de estadísticas | `stats.py` |
| Tablero al pausar, perder y ganar | `UI.scoreboard` |
| Audio | Música distinta por nivel (`music_1..5.wav`) y efectos: disparo, golpe, daño, muerte, recoger, puerta, nivel completado, victoria y game over |
| Flujo de objetos | Botiquín, munición, llave, power-up. Se acumulan, se gastan (munición, llave) y se pierden al morir (llaves) o al acabarse (power-up) |

**Puntos extra incluidos:** cámara que sigue al jugador (niveles de 2048 px en ventana de 960),
puertas con llave, y tutorial contextual en los primeros niveles (cuadros de pista).

## Editar niveles en Tiled

Abre `assets/levels/levelN.tmx` en [Tiled](https://www.mapeditor.org/). Hay dos capas:

- **ground** (capa de tiles): todo tile distinto de 0 es sólido.
- **objects** (capa de objetos, rectángulos): el `Name` define qué es.

| Name | Qué es | Propiedades |
|---|---|---|
| `player_start` | Punto de inicio | |
| `goal` | Meta (bandera) | |
| `door` | Puerta que se abre con llave | |
| `slime`, `orc` | Enemigo con patrulla A↔B | `dist` (px, distancia de la patrulla), `speed` (opcional) |
| `bat` | Enemigo con waypoints | `route` (nombre de la ruta) |
| `waypoint` | Punto de una ruta | `route` (texto), `idx` (orden 0, 1, 2...) |
| `skeleton`, `demon` | Enemigo con máquina de estados | `dist` (patrulla), `speed` (opcional) |
| `health`, `ammo`, `key`, `power` | Objetos recolectables | |
| `hint` | Zona que muestra un mensaje | `text` |

Propiedades del mapa: `title`, `music`, `requires_clear` (la meta solo funciona sin enemigos vivos),
`sky_top` y `sky_bottom` (colores del cielo).

## Cambiar los sprites por los tuyos

Cada hoja de `assets/sprites/<nombre>.png` mide **192 x 240 px**: 4 columnas (frames) por 5 filas
de 48 x 48 px, en este orden: `idle`, `walk`, `jump`, `attack`, `hurt`. Dibuja mirando a la derecha
(el juego voltea el sprite solo) y apoya los pies cerca de la fila 46. Reemplaza el PNG con el mismo
nombre y listo. Lo mismo aplica a los `.wav` de `assets/sounds/`.

## Plan de commits sugerido (piden varios)

1. `Estructura inicial del proyecto y settings`
2. `Generador de recursos: tileset, sprites y sonidos`
3. `Carga de niveles con pytmx y colisiones con el escenario`
4. `Jugador: movimiento, salto y animaciones por estado`
5. `Disparo, golpe cuerpo a cuerpo y balas`
6. `Enemigos: patrulla A-B y waypoints`
7. `Enemigos: maquina de estados PATROL/CHASE/RETURN`
8. `Vidas, daño, muerte y game over`
9. `Clase GameStats y HUD`
10. `Tablero de estadisticas: pausa, game over y victoria`
11. `Objetos: botiquin, municion, llave y power-up`
12. `Puertas, meta y transicion entre niveles`
13. `Audio: musica por nivel y efectos`
14. `Camara, pistas de tutorial y ajustes finales`
