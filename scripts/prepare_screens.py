"""Compose the supplied screenshots with the original PNG bezels. Requires Pillow."""
import argparse
import json
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "public/assets/screens"
BEZELS = {"ipad", "iphone", "iphone-duo-landscape", "iphone-duo-outer-display"}


@lru_cache(maxsize=5)
def prepare_bezel(name, rotate):
    with Image.open(ROOT / f"{name}.png") as source:
        bezel = source.convert("RGBA")
    if rotate:
        bezel = bezel.transpose(Image.Transpose.ROTATE_90)
    bounds = bezel.getchannel("A").getbbox()
    bezel = bezel.crop(bounds)
    # Only the connected central opening receives screen pixels. Exterior
    # transparency, buttons, camera cutouts and body come from the bezel PNG.
    opening = bezel.getchannel("A").point(lambda a: 255 if a >= 128 else 0)
    ImageDraw.floodfill(opening, (bezel.width // 2, bezel.height // 2), 128)
    opening = opening.point(lambda value: 255 if value == 128 else 0)
    return bezel, opening.filter(ImageFilter.MaxFilter(3)), opening.getbbox()


def compose(path):
    with Image.open(path) as source:
        screen = source.convert("RGB")
    portrait = screen.height > screen.width
    if path.stem.startswith("iphone-duo-"):
        model = "iphone-duo-outer-display" if portrait else "iphone-duo-landscape"
    else:
        model = path.stem.split("-")[0]
    bezel, mask, (left, top, right, bottom) = prepare_bezel(model, model == "ipad" and portrait)
    width, height = right - left, bottom - top
    if abs((screen.width / screen.height) / (width / height) - 1) > .025:
        raise ValueError(f"{path.name} does not match the display opening in {model}.png")
    fitted = ImageOps.contain(screen, (width, height), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", bezel.size, "black")
    canvas.paste(fitted, (left + (width - fitted.width) // 2, top + (height - fitted.height) // 2))
    canvas.putalpha(mask)
    canvas.alpha_composite(bezel)
    return canvas


def main(english=None):
    source_dir = english if english else ROOT
    output = OUTPUT / ("en" if english else "de")
    metadata = ROOT / "src/screen-sizes.json"
    dimensions = json.loads(metadata.read_text(encoding="utf-8")) if metadata.exists() else {}
    sources = sorted(path for path in source_dir.glob("*-en.png" if english else "*.png")
                     if path.stem.startswith(("iphone-", "ipad-")) and path.stem not in BEZELS)
    if not sources:
        raise SystemExit(f"No matching screenshot PNGs found in {source_dir}.")
    output.mkdir(parents=True, exist_ok=True)
    for path in sources:
        name = path.stem[:-3] if english else path.stem
        result = compose(path)
        phone = path.stem.startswith("iphone-") and result.height > result.width
        widths = (360, 660) if phone else (640, 1200)
        size = {"width": widths[-1], "height": round(widths[-1] * result.height / result.width), "shape": "phone" if phone else "tablet"}
        if english and dimensions.get(name) != size:
            raise ValueError(f"{path.name} must match the dimensions of the default screenshot {name}.")
        for width in widths:
            height = round(width * result.height / result.width)
            image = result.resize((width, height), Image.Resampling.LANCZOS)
            image.save(output / f"{name}-{width}.webp", quality=88, method=5)
        dimensions[name] = size
    if not english:
        metadata.write_text(json.dumps(dimensions, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--english", type=Path, metavar="DIRECTORY", help="Prepare English screenshots named *-en.png.")
    main(parser.parse_args().english)
