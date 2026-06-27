import pygame

from code.AssetLoader import load_image
from code.Const import WIN_WIDTH


class GrammyProjectile:

    image_cache = None

    def __init__(self, x, y, direction):
        if GrammyProjectile.image_cache is None:
            GrammyProjectile.image_cache = load_image(
                "assets/effects/grammy.png",
                target_height=28,
                fallback_size=(24, 24),
                fallback_color=(230, 190, 70),
                trim=True,
            )

        self.image = GrammyProjectile.image_cache
        self.direction = 1 if direction >= 0 else -1
        self.speed = 8
        self.damage = 1
        self.alive = True
        self.rect = self.image.get_rect(center=(x, y))

    def update(self, dt):
        self.rect.x += int(self.direction * self.speed * dt * 60)

        if self.rect.right < -20 or self.rect.left > WIN_WIDTH + 20:
            self.alive = False

    def draw(self, screen):
        image = self.image
        if self.direction < 0:
            image = pygame.transform.flip(self.image, True, False)

        screen.blit(image, self.rect)
