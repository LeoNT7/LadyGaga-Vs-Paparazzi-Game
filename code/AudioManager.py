import random
from pathlib import Path

import pygame


class AudioManager:

    def __init__(self, base_dir=None):
        self.base_dir = base_dir or Path(__file__).resolve().parent.parent
        self.sounds_dir = self.base_dir / "assets" / "sounds"
        self.enabled = True
        self.sound_cache = {}
        self.current_music = None
        self.prefix_volumes = {
            "backgroundeffectaudio": 0.25,
            "paparaziatack": 0.30,
        }

        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
        except pygame.error as error:
            print(f"[audio] Audio desativado: {error}")
            self.enabled = False

    def _matching_files(self, text):
        if not self.sounds_dir.exists():
            print(f"[audio] Pasta de sons nao encontrada: {self.sounds_dir}")
            return []

        text = text.lower()
        return sorted(
            [
                path for path in self.sounds_dir.iterdir()
                if path.is_file() and text in path.name.lower()
            ],
            key=lambda path: path.name.lower(),
        )

    def _exact_or_partial(self, name):
        exact = self.sounds_dir / name
        if exact.exists():
            return exact

        matches = self._matching_files(name)
        if matches:
            return matches[0]

        stem = Path(name).stem
        matches = self._matching_files(stem)
        if matches:
            return matches[0]

        return None

    def stop_music(self):
        if not self.enabled:
            return

        try:
            pygame.mixer.music.stop()
            self.current_music = None
        except pygame.error as error:
            print(f"[audio] Falha ao parar musica: {error}")

    def play_music(self, name, loops=-1, volume=0.45):
        if not self.enabled:
            return

        path = self._exact_or_partial(name)
        if path is None:
            print(f"[audio] Musica nao encontrada: {name}")
            self.stop_music()
            return

        if self.current_music == path:
            return

        try:
            pygame.mixer.music.stop()
            pygame.mixer.music.load(path)
            pygame.mixer.music.set_volume(volume)
            pygame.mixer.music.play(loops)
            self.current_music = path
        except pygame.error as error:
            print(f"[audio] Falha ao tocar musica {path}: {error}")

    def play_effect(self, name, volume=0.65):
        if not self.enabled:
            return

        path = self._exact_or_partial(name)
        if path is None:
            print(f"[audio] Efeito nao encontrado: {name}")
            return

        try:
            sound = self.sound_cache.get(path)
            if sound is None:
                sound = pygame.mixer.Sound(path)
                self.sound_cache[path] = sound

            sound.set_volume(volume)
            sound.play()
        except pygame.error as error:
            print(f"[audio] Falha ao tocar efeito {path}: {error}")

    def play_random_with_prefix(self, prefix, volume=0.65):
        if not self.enabled:
            return

        matches = self._matching_files(prefix)
        if not matches:
            print(f"[audio] Nenhum efeito encontrado com prefixo: {prefix}")
            return

        volume = self.prefix_volumes.get(prefix.lower(), volume)
        self.play_effect(random.choice(matches).name, volume=volume)

    def play_victory_music(self):
        self.stop_music()
        self.play_effect("lady-gaga-cherry-cherry-boom-boom-eh-eh.mp3", volume=0.8)
        self.play_music("Music-BadRomanceWin.mp3", loops=-1, volume=0.45)
