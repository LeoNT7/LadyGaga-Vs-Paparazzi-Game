import pygame
from pathlib import Path

from code.Const import GROUND_Y, WIN_WIDTH


class Player:

    def __init__(self):

        self.base_dir = Path(__file__).resolve().parent.parent
        self.player_height = 125

        self.walk_frames = self.load_frames(
            "assets/player/gagaWalkFrames"
        )

        self.current_frame = 0
        self.animation_timer = 0
        self.animation_speed = 6

        self.image = self.walk_frames[0]

        self.rect = self.image.get_rect()
        self.rect.x = 80
        self.rect.bottom = GROUND_Y + 4

        self.speed = 5
        self.facing_right = True

        self.vel_y = 0
        self.gravity = 0.8
        self.jump_force = -15
        self.on_ground = True

    def load_frames(self, folder_path):

        frames_folder = self.base_dir / folder_path

        files = sorted(
            frames_folder.glob("*.png"),
            key=lambda file: int(file.stem.split("_")[-1])
        )

        frames = []

        for file in files:

            img = pygame.image.load(file).convert_alpha()

            crop_rect = img.get_bounding_rect()
            img = img.subsurface(crop_rect).copy()

            scale = self.player_height / img.get_height()
            new_width = int(img.get_width() * scale)

            img = pygame.transform.scale(
                img,
                (new_width, self.player_height)
            )

            frames.append(img)

        if not frames:
            raise Exception(f"Nenhum frame encontrado em: {frames_folder}")

        return frames

    def update(self):

        keys = pygame.key.get_pressed()
        moving = False

        if keys[pygame.K_a]:
            self.rect.x -= self.speed
            self.facing_right = False
            moving = True

        if keys[pygame.K_d]:
            self.rect.x += self.speed
            self.facing_right = True
            moving = True

        if self.rect.left < 0:
            self.rect.left = 0

        if self.rect.right > WIN_WIDTH:
            self.rect.right = WIN_WIDTH

        if keys[pygame.K_SPACE] and self.on_ground:
            self.vel_y = self.jump_force
            self.on_ground = False

        self.vel_y += self.gravity
        self.rect.y += self.vel_y

        if self.rect.bottom >= GROUND_Y + 4:
            self.rect.bottom = GROUND_Y + 4
            self.vel_y = 0
            self.on_ground = True

        if moving and self.on_ground:
            self.animate()
        else:
            self.current_frame = 0
            self.image = self.walk_frames[0]

    def animate(self):

        old_center = self.rect.centerx
        old_bottom = self.rect.bottom

        self.animation_timer += 1

        if self.animation_timer >= self.animation_speed:

            self.animation_timer = 0
            self.current_frame += 1

            if self.current_frame >= len(self.walk_frames):
                self.current_frame = 0

            self.image = self.walk_frames[self.current_frame]

            self.rect = self.image.get_rect()
            self.rect.centerx = old_center
            self.rect.bottom = old_bottom

    def draw(self, screen):

        image = self.image

        if not self.facing_right:
            image = pygame.transform.flip(
                self.image,
                True,
                False
            )

        screen.blit(
            image,
            self.rect
        )