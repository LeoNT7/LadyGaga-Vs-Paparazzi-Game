import pygame
import os

from code.Const import WIN_WIDTH, WIN_HEIGHT


class Ground:

    def __init__(self):

        base_dir = os.path.dirname(__file__)

        self.image = pygame.image.load(
            os.path.join(
                base_dir,
                "../assets/background/tileset.png"
            )
        ).convert_alpha()

        # Usa a mesma proporção do cenário original
        scale = WIN_HEIGHT / 224

        new_width = int(self.image.get_width() * scale)
        new_height = int(self.image.get_height() * scale)

        self.image = pygame.transform.scale(
            self.image,
            (new_width, new_height)
        )

        self.y = WIN_HEIGHT - self.image.get_height()
        self.speed = 1.6

    def draw(self, screen, camera_x):

        width = self.image.get_width()

        offset = (camera_x * self.speed) % width
        x = -offset

        while x < WIN_WIDTH:

            screen.blit(
                self.image,
                (x, self.y)
            )

            x += width