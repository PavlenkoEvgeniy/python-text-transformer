"""Generate the application icon in PNG, ICO, and ICNS formats.

The icon is a rounded gradient tile with a bold "Aa" wordmark: the "A" is white,
the "a" amber, and an amber bar underlines the pair like a text cursor. It is
meant to read as "text case" at 16 px and stay elegant at 1024 px.

Run from the repository root:

    python tools/generate_icon.py

Requires Pillow. The script uses the first available bold system font and falls
back to Pillow's bundled font, so it runs on Linux, Windows, and macOS.
"""

from __future__ import annotations

import io
import struct
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
PACKAGE = ROOT / "src" / "text_transformer"
PACKAGING_ICON = ROOT / "packaging" / "linux" / "text-transformer.png"

# Supersampled canvas; the final icon is downscaled to 1024.
S = 2048
FINAL_SIZE = 1024
PACKAGE_SIZE = 256
ABOUT_SIZE = 96

GRADIENT_STOPS = (
    (30, 27, 75),     # indigo-950
    (91, 33, 182),    # purple-800
    (190, 24, 93),    # pink-700
)
INK = (15, 23, 42, 255)
WHITE = (255, 255, 255, 255)
AMBER = (251, 191, 36, 255)

FONT_CANDIDATES = (
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
)


def lerp(
    start: tuple[int, int, int], end: tuple[int, int, int], t: float
) -> tuple[int, int, int]:
    """Linearly interpolate between two RGB colors."""
    return tuple(round(a + (b - a) * t) for a, b in zip(start, end))


def gradient_color(t: float) -> tuple[int, int, int]:
    """Sample the three-stop gradient at ``t`` in [0, 1]."""
    t = min(max(t, 0.0), 1.0)
    last = len(GRADIENT_STOPS) - 1
    position = t * last
    index = min(int(position), last - 1)
    local = position - index
    return lerp(GRADIENT_STOPS[index], GRADIENT_STOPS[index + 1], local)


def diagonal_gradient(size: int) -> Image.Image:
    """Top-left to bottom-right three-stop gradient."""
    small = 512
    gradient = Image.new("RGB", (small, small))
    pixels = gradient.load()
    for y in range(small):
        for x in range(small):
            pixels[x, y] = gradient_color((x + y) / (2 * (small - 1)))
    return gradient.resize((size, size), Image.Resampling.BICUBIC)


def rounded_mask(width: int, height: int, radius: int) -> Image.Image:
    """Anti-aliased rounded-rectangle mask."""
    mask = Image.new("L", (width, height), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [0, 0, width - 1, height - 1], radius=radius, fill=255
    )
    return mask


def load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """Return a bold font at ``size``, falling back to Pillow's default."""
    for candidate in FONT_CANDIDATES:
        path = Path(candidate)
        if path.is_file():
            try:
                return ImageFont.truetype(str(path), size)
            except OSError:
                continue
    try:
        return ImageFont.load_default(size=size)
    except TypeError:  # Pillow < 10.1
        return ImageFont.load_default()


def draw_wordmark(image: Image.Image, size: int) -> None:
    """Draw the "Aa" wordmark, its shadow, and the amber underline."""
    font = load_font(int(0.50 * size))
    text = "Aa"

    bbox = font.getbbox(text)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    x = (size - text_width) / 2 - bbox[0]
    y = (size - text_height) / 2 - bbox[1] + 0.005 * size

    shadow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).text(
        (x, y + 0.026 * size), text, font=font, fill=(15, 23, 42, 120)
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(int(0.016 * size)))
    image.alpha_composite(shadow)

    draw = ImageDraw.Draw(image)
    advance = font.getlength("A")
    draw.text((x, y), "A", font=font, fill=WHITE)
    draw.text((x + advance, y), "a", font=font, fill=AMBER)

    # Amber underline: the text-caret cue.
    bar_height = int(0.016 * size)
    bar_y = y + bbox[3] + 0.035 * size
    bar_left = x + 0.02 * size
    bar_right = x + text_width - 0.02 * size
    draw.rounded_rectangle(
        [bar_left, bar_y, bar_right, bar_y + bar_height],
        radius=bar_height // 2,
        fill=AMBER,
    )


def draw_icon(size: int = S) -> Image.Image:
    """Render the icon at the given (supersampled) size."""
    background = diagonal_gradient(size).convert("RGBA")
    tile_mask = rounded_mask(size, size, int(0.225 * size))
    background.putalpha(tile_mask)

    # Soft top-left highlight.
    highlight = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(highlight).ellipse(
        [int(-0.38 * size), int(-0.58 * size), int(0.96 * size), int(0.46 * size)],
        fill=(255, 255, 255, 28),
    )
    highlight = highlight.filter(ImageFilter.GaussianBlur(int(0.045 * size)))
    highlight.putalpha(ImageChops.multiply(highlight.getchannel("A"), tile_mask))
    background = Image.alpha_composite(background, highlight)

    draw_wordmark(background, size)

    return background.resize((FINAL_SIZE, FINAL_SIZE), Image.Resampling.LANCZOS)


def write_icns(image: Image.Image, path: Path) -> None:
    """Write an ICNS container with standard PNG-based chunk types."""
    chunks = []
    for chunk_size, chunk_type in (
        (16, b"icp4"),
        (32, b"icp5"),
        (64, b"icp6"),
        (128, b"ic07"),
        (256, b"ic08"),
        (512, b"ic09"),
        (1024, b"ic10"),
    ):
        buffer = io.BytesIO()
        image.resize((chunk_size, chunk_size), Image.Resampling.LANCZOS).save(
            buffer, format="PNG"
        )
        payload = buffer.getvalue()
        chunks.append(chunk_type + struct.pack(">I", len(payload) + 8) + payload)

    body = b"".join(chunks)
    path.write_bytes(b"icns" + struct.pack(">I", len(body) + 8) + body)


def main() -> None:
    """Generate every icon artifact."""
    ASSETS.mkdir(exist_ok=True)
    PACKAGE.mkdir(parents=True, exist_ok=True)
    PACKAGING_ICON.parent.mkdir(parents=True, exist_ok=True)

    icon = draw_icon()
    icon.save(ASSETS / "icon.png", optimize=True)
    icon.save(
        ASSETS / "icon.ico",
        format="ICO",
        sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
    )
    write_icns(icon, ASSETS / "icon.icns")

    package_icon = icon.resize((PACKAGE_SIZE, PACKAGE_SIZE), Image.Resampling.LANCZOS)
    package_icon.save(PACKAGE / "icon.png", optimize=True)
    package_icon.save(PACKAGING_ICON, optimize=True)
    icon.resize((ABOUT_SIZE, ABOUT_SIZE), Image.Resampling.LANCZOS).save(
        PACKAGE / "icon-96.png", optimize=True
    )

    for path in (
        ASSETS / "icon.png",
        ASSETS / "icon.ico",
        ASSETS / "icon.icns",
        PACKAGE / "icon.png",
        PACKAGE / "icon-96.png",
        PACKAGING_ICON,
    ):
        print(f"Wrote {path}")


if __name__ == "__main__":
    main()
