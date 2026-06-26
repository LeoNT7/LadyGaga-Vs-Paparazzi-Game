import pygame

from pathlib import Path

from code.Const import *
from code.Parallax import Parallax
from code.Player import Player
from code.Ground import Ground

pygame.init()

pygame.mixer.init()

BASE_DIR = Path(__file__).resolve().parent.parent

sounds_folder = BASE_DIR / "assets" / "sounds"

music_files = list(sounds_folder.glob("*Paparazzi*"))

if music_files:
    pygame.mixer.music.load(music_files[0])
    pygame.mixer.music.set_volume(0.40)
    pygame.mixer.music.play(-1)
else:
    print("Música do Paparazzi não encontrada na pasta assets/sounds.")

screen = pygame.display.set_mode(
    (WIN_WIDTH, WIN_HEIGHT)
)

pygame.display.set_caption(
    "Lady Gaga Game"
)

clock = pygame.time.Clock()

parallax = Parallax()
ground = Ground()
player = Player()

camera_x = 0
running = True

while running:

    clock.tick(FPS)

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

    camera_x += 2

    screen.fill((0, 0, 0))

    # Fundo: far, back, middle, near
    parallax.draw_background(
        screen,
        camera_x
    )

    # Chão com tileset
    ground.draw(
        screen,
        camera_x
    )

    # Player
    player.update()
    player.draw(screen)

    # Camada da frente: colunas/mureta
    parallax.draw_foreground(
        screen,
        camera_x
    )

    pygame.display.flip()

pygame.quit()