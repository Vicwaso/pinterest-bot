"""
Builds the actual pin graphic — a branded 1000x1500 image (Pinterest's
recommended pin size), no design tool needed.
"""

import os
import textwrap
from PIL import Image, ImageDraw, ImageFont

from config import OUTPUT_DIR

PIN_WIDTH = 1000
PIN_HEIGHT = 1500

# --- Brand colors: adjust to match SwiftInk's actual palette ---
BRAND_PRIMARY = (17, 24, 39)      # near-black
BRAND_ACCENT = (99, 102, 241)     # indigo — swap for your real brand color
TEXT_LIGHT = (255, 255, 255)

FONT_PATH_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_PATH_REGULAR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def _load_font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def build_pin_image(title: str, product_photo_path: str | None, out_name: str) -> str:
    canvas = Image.new("RGB", (PIN_WIDTH, PIN_HEIGHT), BRAND_PRIMARY)

    if product_photo_path and os.path.exists(product_photo_path):
        photo = Image.open(product_photo_path).convert("RGB")
        photo_ratio = photo.width / photo.height
        canvas_ratio = PIN_WIDTH / PIN_HEIGHT
        if photo_ratio > canvas_ratio:
            new_height = PIN_HEIGHT
            new_width = int(new_height * photo_ratio)
        else:
            new_width = PIN_WIDTH
            new_height = int(new_width / photo_ratio)
        photo = photo.resize((new_width, new_height))
        left = (new_width - PIN_WIDTH) // 2
        top = (new_height - PIN_HEIGHT) // 2
        photo = photo.crop((left, top, left + PIN_WIDTH, top + PIN_HEIGHT))
        canvas.paste(photo, (0, 0))

        overlay = Image.new("RGBA", (PIN_WIDTH, PIN_HEIGHT), (0, 0, 0, 0))
        overlay_draw = ImageDraw.Draw(overlay)
        gradient_height = 600
        for i in range(gradient_height):
            alpha = int(200 * (i / gradient_height))
            overlay_draw.line(
                [(0, PIN_HEIGHT - gradient_height + i), (PIN_WIDTH, PIN_HEIGHT - gradient_height + i)],
                fill=(0, 0, 0, alpha),
            )
        canvas = Image.alpha_composite(canvas.convert("RGBA"), overlay).convert("RGB")

    draw = ImageDraw.Draw(canvas)

    draw.rectangle([(0, 0), (PIN_WIDTH, 12)], fill=BRAND_ACCENT)
    tag_font = _load_font(FONT_PATH_BOLD, 34)
    draw.text((40, 40), "SWIFTINK", font=tag_font, fill=BRAND_ACCENT if not product_photo_path else TEXT_LIGHT)

    title_font = _load_font(FONT_PATH_BOLD, 64)
    wrapped = textwrap.wrap(title, width=18)
    title_y = PIN_HEIGHT - 320 if product_photo_path else PIN_HEIGHT // 2 - (len(wrapped) * 75) // 2
    for line in wrapped:
        draw.text((40, title_y), line, font=title_font, fill=TEXT_LIGHT)
        title_y += 75

    cta_font = _load_font(FONT_PATH_REGULAR, 32)
    draw.text((40, PIN_HEIGHT - 90), "Order on WhatsApp • 24hr turnaround", font=cta_font, fill=TEXT_LIGHT)

    out_path = os.path.join(OUTPUT_DIR, out_name)
    canvas.save(out_path, quality=95)
    return out_path


if __name__ == "__main__":
    path = build_pin_image(
        title="Custom Packaging That Makes Your Brand Unforgettable",
        product_photo_path=None,
        out_name="test_pin.png",
    )
    print(f"Saved: {path}")