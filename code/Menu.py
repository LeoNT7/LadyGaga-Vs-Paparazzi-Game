import pygame

from code.Const import WIN_HEIGHT, WIN_WIDTH


class Menu:

    def __init__(self):
        self.options = ["Jogar", "Score", "Sair"]
        self.selected = 0
        self.title_font = pygame.font.SysFont("arial", 28, bold=True)
        self.option_font = pygame.font.SysFont("arial", 19, bold=True)
        self.info_font = pygame.font.SysFont("arial", 13)

    def handle_events(self, events):
        for event in events:
            if event.type != pygame.KEYDOWN:
                continue

            if event.key in (pygame.K_UP, pygame.K_w):
                self.selected = (self.selected - 1) % len(self.options)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected = (self.selected + 1) % len(self.options)
            elif event.key == pygame.K_RETURN:
                return self.options[self.selected]
            elif event.key == pygame.K_ESCAPE:
                return "Sair"

        return None

    def draw(self, screen):
        screen.fill((22, 12, 34))
        pygame.draw.rect(screen, (64, 23, 86), (0, 0, WIN_WIDTH, 64))
        pygame.draw.line(screen, (210, 94, 180), (64, 63), (WIN_WIDTH - 64, 63), 2)

        title = self.title_font.render("Lady Gaga vs Paparazzi Game", True, (255, 238, 255))
        shadow = self.title_font.render("Lady Gaga vs Paparazzi Game", True, (32, 10, 42))
        screen.blit(shadow, shadow.get_rect(center=(WIN_WIDTH // 2 + 2, 35)))
        screen.blit(title, title.get_rect(center=(WIN_WIDTH // 2, 33)))

        panel_rect = pygame.Rect(0, 0, 286, 144)
        panel_rect.center = (WIN_WIDTH // 2, 154)

        panel = pygame.Surface(panel_rect.size, pygame.SRCALPHA)
        panel.fill((35, 18, 48, 185))
        screen.blit(panel, panel_rect)
        pygame.draw.rect(screen, (180, 72, 165), panel_rect, 2, border_radius=8)
        pygame.draw.rect(screen, (255, 210, 240), panel_rect.inflate(-8, -8), 1, border_radius=6)

        start_y = panel_rect.top + 34
        for index, option in enumerate(self.options):
            selected = index == self.selected
            color = (255, 230, 110) if selected else (235, 220, 245)
            text = self.option_font.render(option, True, color)
            rect = text.get_rect(center=(WIN_WIDTH // 2, start_y + index * 36))

            if selected:
                highlight = rect.inflate(72, 16)
                pygame.draw.rect(screen, (116, 45, 130), highlight, border_radius=6)
                pygame.draw.rect(screen, (242, 118, 203), highlight, 1, border_radius=6)

            screen.blit(text, rect)

        controls = [
            "A/D - Mover",
            "Space - Pular",
            "Enter - Atacar",
            "ESC - Voltar/Sair",
        ]

        footer = pygame.Surface((210, 76), pygame.SRCALPHA)
        footer.fill((10, 8, 18, 95))
        screen.blit(footer, (6, WIN_HEIGHT - 88))

        y = WIN_HEIGHT - 82
        for line in controls:
            text = self.info_font.render(line, True, (230, 225, 238))
            screen.blit(text, (14, y))
            y += 15

        credit = self.info_font.render("Desenvolvido por Leo", True, (255, 214, 120))
        screen.blit(credit, (14, WIN_HEIGHT - 18))


class ResultMenu:

    def __init__(self, title, color):
        self.title = title
        self.color = color
        self.options = ["Voltar ao menu", "Sair"]
        self.selected = 0
        self.title_font = pygame.font.SysFont("arial", 30, bold=True)
        self.font = pygame.font.SysFont("arial", 18, bold=True)
        self.small_font = pygame.font.SysFont("arial", 14)

    def handle_events(self, events):
        for event in events:
            if event.type != pygame.KEYDOWN:
                continue

            if event.key in (pygame.K_UP, pygame.K_w, pygame.K_DOWN, pygame.K_s):
                self.selected = (self.selected + 1) % len(self.options)
            elif event.key == pygame.K_RETURN:
                return self.options[self.selected]
            elif event.key == pygame.K_ESCAPE:
                return "Voltar ao menu"

        return None

    def draw(self, screen, score):
        screen.fill((16, 10, 24))

        title = self.title_font.render(self.title, True, self.color)
        screen.blit(title, title.get_rect(center=(WIN_WIDTH // 2, 72)))

        score_text = self.small_font.render(f"Pontuacao final: {score}", True, (255, 255, 255))
        screen.blit(score_text, score_text.get_rect(center=(WIN_WIDTH // 2, 116)))

        for index, option in enumerate(self.options):
            selected = index == self.selected
            color = (255, 230, 110) if selected else (235, 220, 245)
            text = self.font.render(option, True, color)
            rect = text.get_rect(center=(WIN_WIDTH // 2, 170 + index * 34))

            if selected:
                pygame.draw.rect(screen, (90, 45, 120), rect.inflate(32, 12), border_radius=6)

            screen.blit(text, rect)


def draw_score_screen(screen, score_manager):
    title_font = pygame.font.SysFont("arial", 28, bold=True)
    font = pygame.font.SysFont("arial", 18)
    small_font = pygame.font.SysFont("arial", 13)

    screen.fill((14, 13, 26))

    title = title_font.render("Score", True, (255, 230, 130))
    screen.blit(title, title.get_rect(center=(WIN_WIDTH // 2, 55)))

    lines = [
        f"Ultima pontuacao: {score_manager.last_score}",
        f"Melhor da sessao: {score_manager.best_session}",
        f"Melhor salva: {score_manager.best_saved}",
    ]

    y = 112
    for line in lines:
        text = font.render(line, True, (240, 235, 248))
        screen.blit(text, text.get_rect(center=(WIN_WIDTH // 2, y)))
        y += 34

    hint = small_font.render("Enter ou ESC para voltar", True, (210, 200, 220))
    screen.blit(hint, hint.get_rect(center=(WIN_WIDTH // 2, WIN_HEIGHT - 34)))
