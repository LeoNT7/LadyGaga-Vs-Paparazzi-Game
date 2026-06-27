import pygame

from code.AssetLoader import load_animation
from code.Const import GROUND_Y, PLAYER_MAX_HP, WIN_WIDTH


class Player:

    def __init__(self):

        self.player_height = 125
        self.animations = self._load_animations()
        self.animation = "walk"
        self.frame_index = 0
        self.frame_timer = 0
        self.frame_duration = 0.10

        self.image = self.animations[self.animation][0]

        self.rect = self.image.get_rect()
        self.rect.x = 80
        self.rect.bottom = GROUND_Y + 4

        self.speed = 5
        self.facing_right = True

        self.vel_y = 0
        self.gravity = 0.8
        self.jump_force = -15
        self.on_ground = True

        self.hp = PLAYER_MAX_HP
        self.attack_cooldown = 0
        self.invulnerable_timer = 0
        self.action = None
        self.action_timer = 0

    def _load_animations(self):

        fallback_walk = load_animation(
            "assets/player/gagaWalkFrames",
            target_height=self.player_height,
            fallback_size=(50, self.player_height),
            trim=True,
        )

        animations = {
            "walk": fallback_walk,
            "idle": fallback_walk,
            "run": load_animation("assets/player/gagaAnimations/run", target_height=self.player_height),
            "jump": load_animation("assets/player/gagaAnimations/jump", target_height=self.player_height),
            "attack": load_animation("assets/player/gagaAnimations/attack", target_height=self.player_height),
            "damage": load_animation("assets/player/gagaAnimations/damage", target_height=self.player_height),
            "die": load_animation("assets/player/gagaAnimations/die", target_height=self.player_height),
            "victory": load_animation("assets/player/gagaAnimations/victory", target_height=self.player_height),
        }
        animations["die"] = self._normalize_die_frames(animations["die"], fallback_walk)

        for name, frames in list(animations.items()):
            if not frames:
                animations[name] = fallback_walk

        return animations

    def _fit_frame(self, frame, max_width, max_height):

        width, height = frame.get_size()
        if width <= 0 or height <= 0:
            return frame

        scale = min(max_width / width, max_height / height, 1)
        if scale >= 1:
            return frame

        size = (max(1, int(width * scale)), max(1, int(height * scale)))
        return pygame.transform.smoothscale(frame, size)

    def _normalize_die_frames(self, frames, fallback_walk):

        normal_width = max(frame.get_width() for frame in fallback_walk)
        max_width = max(96, int(normal_width * 2.2))
        min_good_height = int(self.player_height * 0.35)

        normalized_frames = []
        last_good = self._fit_frame(frames[0], max_width, self.player_height)

        for frame in frames:
            normalized = self._fit_frame(frame, max_width, self.player_height)

            if normalized.get_height() < min_good_height:
                normalized = last_good.copy()
            else:
                last_good = normalized

            normalized_frames.append(normalized)

        return normalized_frames

    def _set_animation(self, name):

        if name not in self.animations:
            name = "walk"

        if self.animation == name:
            return

        old_center = self.rect.centerx
        old_bottom = self.rect.bottom
        self.animation = name
        self.frame_index = 0
        self.frame_timer = 0
        self.image = self.animations[name][0]
        self.rect = self.image.get_rect()
        self.rect.centerx = old_center
        self.rect.bottom = old_bottom

    def _animate(self, dt):

        frames = self.animations[self.animation]

        if len(frames) <= 1:
            return

        self.frame_timer += dt

        if self.frame_timer < self.frame_duration:
            return

        self.frame_timer = 0
        next_index = self.frame_index + 1

        if next_index >= len(frames):
            if self.animation in ("die", "victory"):
                next_index = len(frames) - 1
            else:
                next_index = 0

        self.frame_index = next_index

        old_center = self.rect.centerx
        old_bottom = self.rect.bottom
        self.image = frames[self.frame_index]
        self.rect = self.image.get_rect()
        self.rect.centerx = old_center
        self.rect.bottom = old_bottom

    def _locked_action_active(self):

        if self.action in ("die", "victory"):
            return True

        return self.action in ("attack", "damage") and self.action_timer > 0

    def update(self, dt=1 / 60, keys=None, controls_enabled=True):

        if keys is None:
            keys = pygame.key.get_pressed()

        if self.attack_cooldown > 0:
            self.attack_cooldown = max(0, self.attack_cooldown - dt)

        if self.invulnerable_timer > 0:
            self.invulnerable_timer = max(0, self.invulnerable_timer - dt)

        if self.action_timer > 0:
            self.action_timer = max(0, self.action_timer - dt)

            if self.action_timer == 0 and self.action not in ("die", "victory"):
                self.action = None

        moving = False
        can_move = (
            controls_enabled
            and self.hp > 0
            and self.action not in ("damage", "die", "victory")
        )

        if can_move:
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

        self.vel_y += self.gravity * dt * 60
        self.rect.y += int(self.vel_y * dt * 60)

        if self.rect.bottom >= GROUND_Y + 4:
            self.rect.bottom = GROUND_Y + 4
            self.vel_y = 0
            self.on_ground = True

        if self._locked_action_active():
            self._set_animation(self.action)
        elif not self.on_ground:
            self._set_animation("jump")
        elif moving:
            self._set_animation("run")
        else:
            self._set_animation("idle")

        self._animate(dt)

    def jump(self):

        if not self.on_ground or self.hp <= 0 or self.action in ("die", "victory"):
            return False

        self.vel_y = self.jump_force
        self.on_ground = False
        return True

    def attack(self):

        if self.attack_cooldown > 0 or self.hp <= 0 or self.action in ("die", "victory"):
            return False

        self.attack_cooldown = 0.45
        self.action = "attack"
        self.action_timer = 0.32
        self._set_animation("attack")
        return True

    def take_damage(self, amount):

        if self.hp <= 0 or self.invulnerable_timer > 0 or self.action in ("die", "victory"):
            return False

        self.hp = max(0, self.hp - amount)
        self.invulnerable_timer = 0.45

        if self.hp <= 0:
            self.die()
        else:
            self.action = "damage"
            self.action_timer = 0.35
            self._set_animation("damage")

        return True

    def die(self):

        self.hp = 0
        self.action = "die"
        self.action_timer = 1.1
        self._set_animation("die")

    def start_victory(self):

        self.action = "victory"
        self.action_timer = 1.3
        self._set_animation("victory")

    def projectile_origin(self):

        direction = 1 if self.facing_right else -1
        x = self.rect.centerx + direction * max(24, self.rect.width // 3)
        y = self.rect.centery - 10
        return x, y

    def draw(self, screen):

        image = self.image

        if not self.facing_right:
            image = pygame.transform.flip(
                self.image,
                True,
                False
            )

        if self.invulnerable_timer > 0 and int(self.invulnerable_timer * 20) % 2 == 0:
            return

        screen.blit(
            image,
            self.rect
        )
