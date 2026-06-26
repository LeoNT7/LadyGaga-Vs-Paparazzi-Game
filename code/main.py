import pygame

from code.Const import *
from code.Parallax import Parallax
from code.Player import Player
from code.Ground import Ground

pygame.init()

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