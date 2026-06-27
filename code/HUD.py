import pygame

from code.AssetLoader import load_first_png
from code.Const import PLAYER_MAX_HP, WIN_WIDTH


class HUD:

    def __init__(self):
        self.font = pygame.font.SysFont("arial", 15)
        self.small_font = pygame.font.SysFont("arial", 12)
        self.large_font = pygame.font.SysFont("arial", 20, bold=True)
        self.status_image = load_first_png(
            "assets/player/gagaAnimations/status",
            target_height=42,
            fallback_size=(42, 42),
            fallback_color=(160, 80, 210),
        )

    def _format_time(self, seconds):
        seconds = max(0, int(seconds))
        minutes = seconds // 60
        seconds %= 60
        return f"{minutes:02}:{seconds:02}"

    def draw(self, screen, player, score, time_left, wave_label=""):
        time_text = self.large_font.render(self._format_time(time_left), True, (255, 255, 255))
        time_rect = time_text.get_rect(midtop=(WIN_WIDTH // 2, 8))
        screen.blit(time_text, time_rect)

        if wave_label:
            wave_text = self.small_font.render(wave_label, True, (230, 220, 255))
            wave_rect = wave_text.get_rect(midtop=(WIN_WIDTH // 2, time_rect.bottom + 1))
            screen.blit(wave_text, wave_rect)

        score_text = self.font.render(f"Score: {score}", True, (255, 244, 160))
        screen.blit(score_text, (WIN_WIDTH - score_text.get_width() - 10, 10))

        panel = pygame.Surface((190, 56), pygame.SRCALPHA)
        panel.fill((18, 12, 28, 150))
        screen.blit(panel, (8, 260))
        screen.blit(self.status_image, (14, 267))

        name_text = self.font.render("Lady Gaga", True, (215, 120, 255))
        hp_text = self.small_font.render(f"HP: {player.hp} / {PLAYER_MAX_HP}", True, (255, 255, 255))
        screen.blit(name_text, (62, 266))
        screen.blit(hp_text, (62, 286))

        bar_rect = pygame.Rect(62, 303, 112, 7)
        pygame.draw.rect(screen, (55, 40, 65), bar_rect)
        fill_width = int(bar_rect.width * max(0, player.hp) / PLAYER_MAX_HP)
        pygame.draw.rect(screen, (205, 70, 160), (bar_rect.x, bar_rect.y, fill_width, bar_rect.height))
        pygame.draw.rect(screen, (255, 255, 255), bar_rect, 1)
