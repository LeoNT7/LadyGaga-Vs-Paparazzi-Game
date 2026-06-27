from PIL import Image
from pathlib import Path
from collections import deque
import shutil

BASE_DIR = Path(__file__).resolve().parent.parent

player_folder = BASE_DIR / "assets" / "player"
sheet_path = player_folder / "gaga_sheet_white.png"
output_folder = player_folder / "gagaFrames"

# Dimensão da sprite sheet branca que eu gerei
REF_WIDTH = 1254
REF_HEIGHT = 1254

TRIM_TO_CONTENT = True
PADDING = 2

SPRITES = {
    "portrait": [
        (8, 32, 342, 365),
    ],

    "idle": [
        (344, 98, 436, 302),
        (438, 98, 528, 302),
        (529, 98, 622, 302),
    ],

    "walk": [
        (708, 96, 812, 304),
        (804, 96, 894, 304),
        (890, 100, 982, 304),
        (982, 101, 1078, 304),
        (1068, 101, 1158, 304),
        (1143, 101, 1234, 304),
    ],

    "run": [
        (24, 416, 132, 592),
        (127, 416, 238, 592),
        (235, 416, 342, 592),
        (348, 416, 441, 592),
        (441, 416, 543, 592),
        (547, 416, 658, 592),
    ],

    "jump": [
        (735, 450, 820, 592),
        (846, 408, 970, 592),
        (982, 414, 1094, 594),
        (1114, 434, 1203, 594),
    ],

    "attack": [
        (36, 685, 166, 862),
        (176, 685, 267, 862),
        (300, 685, 426, 862),
        (432, 680, 558, 862),
    ],

    "special": [
        (720, 685, 836, 862),
        (850, 680, 966, 862),
    ],

    "special_fx": [
        (900, 675, 1212, 810),
    ],

    "damage": [
        (35, 948, 118, 1124),
        (132, 952, 226, 1124),
        (225, 948, 351, 1124),
    ],

    "die": [
        (394, 960, 489, 1124),
        (498, 1033, 627, 1124),
        (625, 1058, 830, 1124),
    ],

    "victory": [
        (868, 948, 957, 1124),
        (990, 934, 1079, 1124),
        (1128, 948, 1216, 1124),
    ],
}


def scale_box(box, img_width, img_height):
    """
    Ajusta as coordenadas se a imagem estiver em outro tamanho,
    mas mantendo a mesma proporção da sprite sheet original.
    """
    x1, y1, x2, y2 = box

    scale_x = img_width / REF_WIDTH
    scale_y = img_height / REF_HEIGHT

    return (
        int(x1 * scale_x),
        int(y1 * scale_y),
        int(x2 * scale_x),
        int(y2 * scale_y),
    )


def is_white_background(pixel):
    """
    Detecta o fundo branco/cinza-claro da imagem.
    Tentei deixar seguro pra não apagar o cabelo loiro da personagem.
    """
    r, g, b, a = pixel

    if a == 0:
        return True

    is_bright = r >= 238 and g >= 238 and b >= 238
    is_grayish = max(r, g, b) - min(r, g, b) <= 16

    return is_bright and is_grayish


def remove_white_background(image):
    """
    Remove somente o fundo branco conectado às bordas.
    Isso evita apagar detalhes claros internos da sprite.
    """
    image = image.convert("RGBA")
    width, height = image.size
    pixels = image.load()

    visited = set()
    queue = deque()

    # Começa pelas bordas da imagem recortada
    for x in range(width):
        queue.append((x, 0))
        queue.append((x, height - 1))

    for y in range(height):
        queue.append((0, y))
        queue.append((width - 1, y))

    while queue:
        x, y = queue.popleft()

        if (x, y) in visited:
            continue

        visited.add((x, y))

        if not is_white_background(pixels[x, y]):
            continue

        r, g, b, a = pixels[x, y]
        pixels[x, y] = (r, g, b, 0)

        for nx, ny in (
            (x + 1, y),
            (x - 1, y),
            (x, y + 1),
            (x, y - 1),
        ):
            if 0 <= nx < width and 0 <= ny < height:
                if (nx, ny) not in visited:
                    queue.append((nx, ny))

    return image


def trim_transparency(image, padding=2):
    """
    Corta o espaço transparente ao redor da sprite.
    """
    alpha = image.getchannel("A")
    bbox = alpha.getbbox()

    if bbox is None:
        return image

    cropped = image.crop(bbox)

    if padding <= 0:
        return cropped

    final_image = Image.new(
        "RGBA",
        (cropped.width + padding * 2, cropped.height + padding * 2),
        (0, 0, 0, 0),
    )

    final_image.paste(cropped, (padding, padding), cropped)

    return final_image


if not sheet_path.exists():
    raise FileNotFoundError(
        f"Sprite sheet não encontrada: {sheet_path}\n"
        f"Salve a imagem como gaga_sheet_white.png dentro de assets/player"
    )

print(f"Recortando sprites de: {sheet_path}")

sheet = Image.open(sheet_path).convert("RGBA")
img_width, img_height = sheet.size

if output_folder.exists():
    shutil.rmtree(output_folder)

output_folder.mkdir(parents=True, exist_ok=True)

for animation_name, boxes in SPRITES.items():
    animation_folder = output_folder / animation_name
    animation_folder.mkdir(parents=True, exist_ok=True)

    for index, box in enumerate(boxes):
        scaled_box = scale_box(box, img_width, img_height)

        sprite = sheet.crop(scaled_box)
        sprite = remove_white_background(sprite)

        if TRIM_TO_CONTENT:
            sprite = trim_transparency(sprite, PADDING)

        filename = f"gaga_{animation_name}_{index:02}.png"
        sprite.save(animation_folder / filename)

        print(f"Salvo: {animation_name}/{filename}")

print("\nSprites da Gaga recortadas com sucesso!")
print(f"Salvas em: {output_folder}")