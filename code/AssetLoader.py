import re
from pathlib import Path

import pygame


BASE_DIR = Path(__file__).resolve().parent.parent


def natural_key(path):
    parts = re.split(r"(\d+)", Path(path).stem)
    return [int(part) if part.isdigit() else part.lower() for part in parts]


def warn(message):
    print(f"[assets] {message}")


def make_placeholder(size=(32, 32), color=(180, 70, 200), border=(255, 255, 255)):
    surface = pygame.Surface(size, pygame.SRCALPHA)
    surface.fill((*color, 220))
    pygame.draw.rect(surface, border, surface.get_rect(), 2)
    return surface


def scale_keep_aspect(image, target_width=None, target_height=None):
    if target_width is None and target_height is None:
        return image

    width, height = image.get_size()
    if width <= 0 or height <= 0:
        return image

    if target_height is not None:
        scale = target_height / height
        target_width = max(1, int(width * scale))
    else:
        scale = target_width / width
        target_height = max(1, int(height * scale))

    return pygame.transform.smoothscale(image, (target_width, target_height))


def trim_surface(image):
    rect = image.get_bounding_rect()
    if rect.width <= 0 or rect.height <= 0:
        return image
    return image.subsurface(rect).copy()


def load_image(
    relative_path,
    target_width=None,
    target_height=None,
    fallback_size=(32, 32),
    fallback_color=(180, 70, 200),
    trim=False,
):
    path = BASE_DIR / relative_path

    if not path.exists():
        warn(f"Imagem nao encontrada: {path}")
        return make_placeholder(fallback_size, fallback_color)

    try:
        image = pygame.image.load(path).convert_alpha()
        if trim:
            image = trim_surface(image)
        return scale_keep_aspect(image, target_width, target_height)
    except pygame.error as error:
        warn(f"Falha ao carregar imagem {path}: {error}")
        return make_placeholder(fallback_size, fallback_color)


def load_animation(
    relative_folder,
    target_width=None,
    target_height=None,
    fallback_size=(48, 64),
    fallback_color=(180, 70, 200),
    trim=True,
):
    folder = BASE_DIR / relative_folder

    if not folder.exists():
        warn(f"Pasta de animacao nao encontrada: {folder}")
        return [make_placeholder(fallback_size, fallback_color)]

    files = sorted(folder.glob("*.png"), key=natural_key)
    if not files:
        warn(f"Nenhum PNG encontrado em: {folder}")
        return [make_placeholder(fallback_size, fallback_color)]

    frames = []
    for file in files:
        try:
            image = pygame.image.load(file).convert_alpha()
            if trim:
                image = trim_surface(image)
            image = scale_keep_aspect(image, target_width, target_height)
            frames.append(image)
        except pygame.error as error:
            warn(f"Falha ao carregar frame {file}: {error}")

    if not frames:
        warn(f"Usando placeholder para animacao: {folder}")
        frames.append(make_placeholder(fallback_size, fallback_color))

    return frames


def load_first_png(
    relative_folder,
    target_width=None,
    target_height=None,
    fallback_size=(32, 32),
    fallback_color=(180, 70, 200),
):
    folder = BASE_DIR / relative_folder

    if not folder.exists():
        warn(f"Pasta nao encontrada: {folder}")
        return make_placeholder(fallback_size, fallback_color)

    files = sorted(folder.glob("*.png"), key=natural_key)
    if not files:
        warn(f"Nenhum PNG encontrado em: {folder}")
        return make_placeholder(fallback_size, fallback_color)

    return load_image(
        files[0].relative_to(BASE_DIR),
        target_width=target_width,
        target_height=target_height,
        fallback_size=fallback_size,
        fallback_color=fallback_color,
        trim=True,
    )
