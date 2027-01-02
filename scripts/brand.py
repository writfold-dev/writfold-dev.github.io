"""Render the 1200x630 social card and favicon locally; not a CI dependency."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from mark import FOLDS, DARK, LIGHT, svg

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
FOREST, SAGE, COPPER = LIGHT
PAPER = "#F7F4ED"
INK = "#1B211E"
SOFT = "#525953"


def symbol(size):
    image = Image.new("RGB", (size * 4, size * 4), FOREST)
    draw = ImageDraw.Draw(image)
    for face, vertices in FOLDS:
        points = [(round(size * (.52 + .0296 * x)), round(size * (.57 + .0296 * y))) for x, y in vertices]
        draw.polygon(points, fill=DARK[face])
    return image.resize((size, size), Image.Resampling.LANCZOS)


def card():
    image = Image.new("RGB", (1200, 630), PAPER)
    draw = ImageDraw.Draw(image)
    for x in range(62, 345, 18):
        for y in range(104, 536, 18):
            draw.ellipse((x - 1, y - 1, x + 1, y + 1), fill="#BAC6B9")
    for x in (62, 332):
        for y in (104, 518):
            draw.line((x - 8, y, x + 8, y), fill=SAGE, width=2)
            draw.line((x, y - 8, x, y + 8), fill=SAGE, width=2)
    icon = symbol(240)
    mask = Image.new("L", icon.size)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, 239, 239), 46, fill=255)
    image.paste(icon, (76, 195), mask)

    sans_bold = ImageFont.truetype("DejaVuSans-Bold.ttf", 30)
    serif = ImageFont.truetype("DejaVuSerif.ttf", 52)
    mono = ImageFont.truetype("DejaVuSansMono.ttf", 20)
    mono_bold = ImageFont.truetype("DejaVuSansMono-Bold.ttf", 22)

    draw.text((390, 128), "WRITFOLD TOOLCHAIN 2.0", fill=SOFT, font=mono_bold)
    draw.text((390, 182), "Two sharp tools,", fill=INK, font=serif)
    draw.text((390, 246), "not one monolith.", fill=COPPER, font=serif)

    # Tally pill
    draw.rounded_rectangle((390, 344, 720, 444), radius=14, fill="#FDFBF7", outline=FOREST, width=2)
    draw.text((414, 362), "tally", fill=FOREST, font=sans_bold)
    draw.text((414, 404), "Epistemic ledger & gate", fill=SOFT, font=mono)

    # Haft pill
    draw.rounded_rectangle((748, 344, 1110, 444), radius=14, fill="#FDFBF7", outline=COPPER, width=2)
    draw.text((772, 362), "haft", fill=COPPER, font=sans_bold)
    draw.text((772, 404), "Pure-Mealy agent harness", fill=SOFT, font=mono)

    draw.text((390, 496), "writfold.dev  ·  Design & World Charter Spec", fill=SOFT, font=mono)
    return image


def main():
    (ASSETS / "favicon.svg").write_text(svg(DARK, tile=True), encoding="utf-8")
    card().save(ASSETS / "og-image.png", optimize=True)
    print("rendered favicon.svg and og-image.png")


if __name__ == "__main__":
    main()
