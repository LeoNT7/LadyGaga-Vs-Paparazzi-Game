from PIL import Image, ImageSequence
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

player_folder = BASE_DIR / "assets" / "player"
output_folder = player_folder / "gagaWalkFrames"

output_folder.mkdir(parents=True, exist_ok=True)

# Procura qualquer gif dentro de assets/player
gif_files = list(player_folder.glob("*.gif"))

if not gif_files:
    raise FileNotFoundError(
        f"Nenhum arquivo .gif encontrado em: {player_folder}"
    )

gif_path = gif_files[0]

print(f"Extraindo frames de: {gif_path}")

gif = Image.open(gif_path)

# Limpa frames antigos antes de gerar novos
for old_frame in output_folder.glob("*.png"):
    old_frame.unlink()

for index, frame in enumerate(ImageSequence.Iterator(gif)):
    frame = frame.convert("RGBA")
    frame.save(output_folder / f"walk_{index}.png")

print("Frames extraídos com sucesso!")
print(f"Salvos em: {output_folder}")