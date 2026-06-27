import argparse
from pathlib import Path

import pygame

from code.AudioManager import AudioManager
from code.Const import FPS, WIN_HEIGHT, WIN_WIDTH
from code.Game import Game
from code.Menu import Menu, ResultMenu, draw_score_screen
from code.ScoreManager import ScoreManager


MENU = "MENU"
PLAYING = "PLAYING"
SCORE = "SCORE"
VICTORY = "VICTORY"
GAME_OVER = "GAME_OVER"


def run(max_frames=None):
    pygame.init()

    screen = pygame.display.set_mode((WIN_WIDTH, WIN_HEIGHT))
    pygame.display.set_caption("Lady Gaga vs Paparazzi Game")
    clock = pygame.time.Clock()

    base_dir = Path(__file__).resolve().parent.parent
    audio = AudioManager(base_dir)
    score_manager = ScoreManager(base_dir)

    menu = Menu()
    victory_menu = ResultMenu("Vitoria!", (255, 230, 120))
    game_over_menu = ResultMenu("Game Over", (255, 105, 145))
    game = None
    state = MENU
    running = True
    frames = 0

    audio.play_music("Music-BadRomanceMenu.mp3", loops=-1, volume=0.45)

    while running:
        dt = clock.tick(FPS) / 1000
        events = pygame.event.get()

        for event in events:
            if event.type == pygame.QUIT:
                running = False

        if state == MENU:
            choice = menu.handle_events(events)

            if choice == "Jogar":
                game = Game(audio, score_manager)
                state = PLAYING
                audio.play_music("Music-Paparazzi.mp3", loops=-1, volume=0.45)
            elif choice == "Score":
                state = SCORE
            elif choice == "Sair":
                running = False

            menu.draw(screen)

        elif state == SCORE:
            for event in events:
                if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_RETURN):
                    state = MENU
                    audio.play_music("Music-BadRomanceMenu.mp3", loops=-1, volume=0.45)

            draw_score_screen(screen, score_manager)

        elif state == PLAYING:
            result = game.update(dt, events)
            game.draw(screen)

            if result == VICTORY:
                state = VICTORY
            elif result == GAME_OVER:
                state = GAME_OVER

        elif state == VICTORY:
            choice = victory_menu.handle_events(events)
            if choice == "Voltar ao menu":
                state = MENU
                audio.play_music("Music-BadRomanceMenu.mp3", loops=-1, volume=0.45)
            elif choice == "Sair":
                running = False

            victory_menu.draw(screen, score_manager.last_score)

        elif state == GAME_OVER:
            choice = game_over_menu.handle_events(events)
            if choice == "Voltar ao menu":
                state = MENU
                audio.play_music("Music-BadRomanceMenu.mp3", loops=-1, volume=0.45)
            elif choice == "Sair":
                running = False

            game_over_menu.draw(screen, score_manager.last_score)

        pygame.display.flip()

        frames += 1
        if max_frames is not None and frames >= max_frames:
            running = False

    audio.stop_music()
    pygame.quit()
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--smoke-test",
        action="store_true",
        help="Roda poucos frames e fecha, util para validacao automatica.",
    )
    args = parser.parse_args(argv)

    max_frames = 5 if args.smoke_test else None
    return run(max_frames=max_frames)
