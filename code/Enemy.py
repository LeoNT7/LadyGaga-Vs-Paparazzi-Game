import random

import pygame

from code.AssetLoader import load_animation
from code.Const import GROUND_Y, PAPARAZZI_DAMAGE, WIN_WIDTH


class Paparazzi:

    WALKING = "WALKING"
    PRE_ATTACK = "PRE_ATTACK"
    ATTACKING = "ATTACKING"
    DAMAGE = "DAMAGE"
    LEAVING = "LEAVING"
    DYING = "DYING"
    DEAD = "DEAD"

    def __init__(self, side="right", speed=1.2, pre_attack_time=0.65):
        self.side = side
        self.speed = speed
        self.leave_speed = speed + 1.2
        self.pre_attack_time = pre_attack_time
        self.attack_duration = 0.55
        self.damage_duration = 0.25
        self.attack_cooldown = 0
        self.attack_range = 72
        self.max_attacks = 2
        self.attacks_done = 0
        self.did_hit = False
        self.hp = 2
        self.killed_by_player = False

        base = "assets/enemy/enemy/paparazziFrames"
        self.animations = {
            "walk": load_animation(f"{base}/walk", target_height=86, fallback_size=(42, 86)),
            "idle": load_animation(f"{base}/idle", target_height=86, fallback_size=(42, 86)),
            "react": load_animation(f"{base}/react", target_height=86, fallback_size=(42, 86)),
            "talking": load_animation(f"{base}/talking", target_height=86, fallback_size=(42, 86)),
            "attack": load_animation(f"{base}/attack", target_height=86, fallback_size=(42, 86)),
            "damage": load_animation(f"{base}/damage", target_height=86, fallback_size=(42, 86)),
        }

        self.animation = "walk"
        self.frame_index = 0
        self.frame_timer = 0
        self.frame_duration = 0.10
        self.animation_durations = {
            "walk": 0.08,
            "idle": 0.14,
            "react": 0.12,
            "talking": 0.12,
            "attack": 0.10,
            "damage": 0.10,
        }
        self.image = self.animations[self.animation][0]
        self.rect = self.image.get_rect()

        if side == "left":
            self.rect.right = -12
            self.facing_right = True
        else:
            self.rect.left = WIN_WIDTH + 12
            self.facing_right = False

        self.rect.bottom = GROUND_Y + 4
        self.state = self.WALKING
        self.state_timer = 0

    def _set_animation(self, name):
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

        duration = self.animation_durations.get(self.animation, self.frame_duration)
        self.frame_timer += dt
        if self.frame_timer < duration:
            return

        self.frame_timer -= duration
        self.frame_index = (self.frame_index + 1) % len(frames)

        old_center = self.rect.centerx
        old_bottom = self.rect.bottom
        self.image = frames[self.frame_index]
        self.rect = self.image.get_rect()
        self.rect.centerx = old_center
        self.rect.bottom = old_bottom

    def _distance_to_player(self, player):
        return abs(self.rect.centerx - player.rect.centerx)

    def _walk_toward_player(self, player, dt):
        direction = 1 if player.rect.centerx > self.rect.centerx else -1
        self.facing_right = direction > 0
        step = direction * self.speed * dt * 60
        if step > 0:
            step = max(1, round(step))
        else:
            step = min(-1, round(step))

        self.rect.x += step

    def _start_pre_attack(self):
        self.state = self.PRE_ATTACK
        self.state_timer = 0
        self.did_hit = False
        self._set_animation(random.choice(["react", "talking"]))
        return "paparazzi_talk"

    def _start_attack(self):
        self.state = self.ATTACKING
        self.state_timer = 0
        self.did_hit = False
        self.attacks_done += 1
        self._set_animation("attack")
        return "paparazzi_attack"

    def take_damage(self, amount=1):
        if self.state in (self.DYING, self.DEAD):
            return False

        self.hp -= amount
        self.state_timer = 0

        if self.hp <= 0:
            self.state = self.DYING
            self.killed_by_player = True
            self._set_animation("damage")
            return True

        self.state = self.DAMAGE
        self._set_animation("damage")
        return False

    def update(self, dt, player):
        self.state_timer += dt
        event = None
        damage_to_player = 0

        if self.attack_cooldown > 0:
            self.attack_cooldown = max(0, self.attack_cooldown - dt)

        if self.state == self.WALKING:
            self._set_animation("walk")
            if self._distance_to_player(player) <= self.attack_range:
                if self.attack_cooldown <= 0:
                    event = self._start_pre_attack()
                else:
                    self._set_animation("idle")
            else:
                self._walk_toward_player(player, dt)

        elif self.state == self.PRE_ATTACK:
            self.facing_right = player.rect.centerx > self.rect.centerx
            if self.state_timer >= self.pre_attack_time:
                event = self._start_attack()

        elif self.state == self.ATTACKING:
            hit_moment = self.state_timer >= self.attack_duration * 0.45
            if hit_moment and not self.did_hit:
                self.did_hit = True
                in_range = self._distance_to_player(player) <= self.attack_range + 18
                if in_range and player.on_ground:
                    damage_to_player = PAPARAZZI_DAMAGE

            if self.state_timer >= self.attack_duration:
                if self.attacks_done >= self.max_attacks:
                    self.state = self.LEAVING
                    self.state_timer = 0
                else:
                    self.state = self.WALKING
                    self.attack_cooldown = 0.9

        elif self.state == self.DAMAGE:
            if self.state_timer >= self.damage_duration:
                self.state = self.WALKING
                self.attack_cooldown = 0.5

        elif self.state == self.DYING:
            if self.state_timer >= self.damage_duration:
                self.state = self.DEAD

        elif self.state == self.LEAVING:
            self._set_animation("walk")
            direction = -1 if self.side == "left" else 1
            self.facing_right = direction > 0
            step = direction * self.leave_speed * dt * 60
            if step > 0:
                step = max(1, round(step))
            else:
                step = min(-1, round(step))

            self.rect.x += step

            if self.rect.right < -40 or self.rect.left > WIN_WIDTH + 40:
                self.state = self.DEAD

        self._animate(dt)
        return event, damage_to_player

    def is_dead(self):
        return self.state == self.DEAD

    def can_be_hit(self):
        return self.state not in (self.DYING, self.DEAD, self.LEAVING)

    def hitbox(self):
        return self.rect.inflate(-16, -8)

    def draw(self, screen):
        image = self.image
        if not self.facing_right:
            image = pygame.transform.flip(self.image, True, False)

        screen.blit(image, self.rect)
