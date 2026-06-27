import random

import pygame

from code.Const import FPS, GROUND_Y, PAPARAZZI_SCORE, TIME_LIMIT_SECONDS
from code.Enemy import Paparazzi
from code.Ground import Ground
from code.HUD import HUD
from code.Parallax import Parallax
from code.Player import Player
from code.Projectile import GrammyProjectile


class Game:

    def __init__(self, audio, score_manager):
        self.audio = audio
        self.score_manager = score_manager
        self.parallax = self._safe_create(Parallax, "parallax")
        self.ground = self._safe_create(Ground, "ground")
        self.player = Player()
        self.hud = HUD()

        self.camera_x = 0
        self.projectiles = []
        self.enemies = []
        self.score = 0
        self.time_left = TIME_LIMIT_SECONDS

        self.wave = 1
        self.wave_phase = 0
        self.wave_spawned = 0
        self.spawn_timer = 0

        self.ending_state = None
        self.ending_timer = 0
        self.final_submitted = False

    def _safe_create(self, factory, name):
        try:
            return factory()
        except (OSError, pygame.error) as error:
            print(f"[game] Falha ao carregar {name}: {error}")
            return None

    def _spawn_enemy(self, side, speed=1.2, pre_attack_time=0.65):
        existing_on_side = len(
            [
                enemy for enemy in self.enemies
                if enemy.side == side and not enemy.is_dead()
            ]
        )
        enemy = Paparazzi(
            side=side,
            speed=speed,
            pre_attack_time=pre_attack_time,
        )
        offset = existing_on_side * 46

        if side == "left":
            enemy.rect.x -= offset
        else:
            enemy.rect.x += offset

        self.enemies.append(enemy)

    def _active_enemy_count(self):
        return len([enemy for enemy in self.enemies if not enemy.is_dead()])

    def _update_waves(self, dt):
        if self.ending_state:
            return

        if self.wave == 1:
            if self.wave_phase == 0:
                self._spawn_enemy("right", speed=1.0, pre_attack_time=0.8)
                self._spawn_enemy("right", speed=1.0, pre_attack_time=0.8)
                self.wave_phase = 1
            elif self.wave_phase == 1 and self._active_enemy_count() == 0:
                self._spawn_enemy("left", speed=1.05, pre_attack_time=0.75)
                self._spawn_enemy("left", speed=1.05, pre_attack_time=0.75)
                self.wave_phase = 2
            elif self.wave_phase == 2 and self._active_enemy_count() == 0:
                self._next_wave()

        elif self.wave == 2:
            if self.wave_phase == 0:
                self._spawn_enemy("left", speed=1.25, pre_attack_time=0.65)
                self.spawn_timer = 3.0
                self.wave_phase = 1
            elif self.wave_phase == 1:
                self.spawn_timer -= dt
                if self.spawn_timer <= 0:
                    self._spawn_enemy("right", speed=1.3, pre_attack_time=0.6)
                    self.wave_phase = 2
            elif self.wave_phase == 2 and self._active_enemy_count() == 0:
                self._next_wave()

        elif self.wave == 3:
            self.spawn_timer -= dt
            if self.wave_spawned < 4 and self.spawn_timer <= 0:
                side = random.choice(["left", "right"])
                self._spawn_enemy(side, speed=random.uniform(1.25, 1.55), pre_attack_time=0.55)
                self.wave_spawned += 1
                self.spawn_timer = 1.2

            if self.wave_spawned >= 4 and self._active_enemy_count() == 0:
                self._next_wave()

        elif self.wave == 4:
            self.spawn_timer -= dt
            can_spawn = self._active_enemy_count() < 6
            if self.wave_spawned < 8 and can_spawn and self.spawn_timer <= 0:
                side = random.choice(["left", "right"])
                self._spawn_enemy(side, speed=random.uniform(1.35, 1.85), pre_attack_time=0.5)
                self.wave_spawned += 1
                self.spawn_timer = random.uniform(0.55, 1.0)

            if self.wave_spawned >= 8 and self._active_enemy_count() == 0:
                self._trigger_victory()

    def _next_wave(self):
        self.wave += 1
        self.wave_phase = 0
        self.wave_spawned = 0
        self.spawn_timer = 0

    def _trigger_victory(self):
        if self.ending_state:
            return

        self.ending_state = "VICTORY"
        self.ending_timer = 1.5
        self.player.start_victory()
        self.audio.play_victory_music()

    def _trigger_game_over(self, reason="hp"):
        if self.ending_state:
            return

        self.ending_state = "GAME_OVER"
        self.ending_timer = 1.2
        self.audio.stop_music()

        if reason == "hp":
            self.audio.play_effect("gaga-dead.wav", volume=0.85)
            self.player.die()

    def _submit_final_score(self):
        if self.final_submitted:
            return

        self.score_manager.submit(self.score)
        self.final_submitted = True

    def handle_events(self, events):
        if self.ending_state:
            return

        for event in events:
            if event.type != pygame.KEYDOWN:
                continue

            if event.key == pygame.K_SPACE:
                if self.player.jump():
                    self.audio.play_effect("all-jump.wav", volume=0.65)
            elif event.key == pygame.K_RETURN:
                if self.player.attack():
                    x, y = self.player.projectile_origin()
                    direction = 1 if self.player.facing_right else -1
                    self.projectiles.append(GrammyProjectile(x, y, direction))
                    self.audio.play_random_with_prefix("gagaspeaks", volume=0.75)

    def update(self, dt, events):
        self.handle_events(events)

        if self.ending_state:
            self.ending_timer -= dt
            self.player.update(dt, controls_enabled=False)
            if self.ending_timer <= 0:
                self._submit_final_score()
                return self.ending_state
            return None

        self.camera_x += 2 * dt * FPS
        self.time_left -= dt

        if self.time_left <= 0:
            self.time_left = 0
            self._trigger_game_over(reason="time")

        self.player.update(dt)
        self._update_waves(dt)

        for projectile in self.projectiles:
            projectile.update(dt)

        for enemy in self.enemies:
            event, damage = enemy.update(dt, self.player)

            if event == "paparazzi_talk":
                self.audio.play_random_with_prefix("backgroundeffectaudio")
            elif event == "paparazzi_attack":
                self.audio.play_random_with_prefix("PaparaziAtack")

            if damage and self.player.take_damage(damage):
                self.audio.play_effect("all-damage.wav", volume=0.75)
                if self.player.hp <= 0:
                    self._trigger_game_over(reason="hp")

        for projectile in self.projectiles:
            if not projectile.alive:
                continue

            for enemy in self.enemies:
                if not enemy.can_be_hit():
                    continue

                if projectile.rect.colliderect(enemy.hitbox()):
                    projectile.alive = False
                    killed = enemy.take_damage(projectile.damage)
                    self.audio.play_effect("all-damage.wav", volume=0.6)
                    if killed:
                        self.score += PAPARAZZI_SCORE
                    break

        self.projectiles = [projectile for projectile in self.projectiles if projectile.alive]
        self.enemies = [enemy for enemy in self.enemies if not enemy.is_dead()]

        return None

    def draw(self, screen):
        if self.parallax is not None:
            self.parallax.draw_background(screen, self.camera_x)
        else:
            screen.fill((26, 18, 42))

        if self.ground is not None:
            self.ground.draw(screen, self.camera_x)
        else:
            pygame.draw.rect(screen, (70, 48, 82), (0, GROUND_Y, screen.get_width(), 40))

        for projectile in self.projectiles:
            projectile.draw(screen)

        for enemy in self.enemies:
            enemy.draw(screen)

        self.player.draw(screen)
        if self.parallax is not None:
            self.parallax.draw_foreground(screen, self.camera_x)

        self.hud.draw(screen, self.player, self.score, self.time_left, f"Wave {self.wave}")
