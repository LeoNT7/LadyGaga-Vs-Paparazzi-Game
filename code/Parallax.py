import pygame
import os

from code.Const import WIN_WIDTH, WIN_HEIGHT


class Parallax:

    def __init__(self):

        base_dir = os.path.dirname(__file__)

        self.background_layers = []
        self.foreground_layer = None

        files = [
            ("far.png", 0.2),
            ("back.png", 0.4),
            ("middle.png", 0.8),
            ("near.png", 1.2),
        ]

        for filename, speed in files:
            img = self.load_layer(base_dir, filename)

            self.background_layers.append({
                "image": img,
                "speed": speed
            })

        self.foreground_layer = {
            "image": self.load_layer(base_dir, "foreground.png"),
            "speed": 1.6
        }

    def load_layer(self, base_dir, filename):

        img = pygame.image.load(
            os.path.join(
                base_dir,
                "../assets/background",
                filename
            )
        ).convert_alpha()

        scale = WIN_HEIGHT / img.get_height()
        new_width = int(img.get_width() * scale)

        img = pygame.transform.scale(
            img,
            (new_width, WIN_HEIGHT)
        )

        return img

    def draw_layer(self, screen, layer, camera_x):

        img = layer["image"]
        width = img.get_width()

        offset = (camera_x * layer["speed"]) % width
        x = -offset

        while x < WIN_WIDTH:
            screen.blit(img, (x, 0))
            x += width

    def draw_background(self, screen, camera_x):

        for layer in self.background_layers:
            self.draw_layer(screen, layer, camera_x)

    def draw_foreground(self, screen, camera_x):

        self.draw_layer(
            screen,
            self.foreground_layer,
            camera_x
        )