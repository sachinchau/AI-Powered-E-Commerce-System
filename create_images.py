"""
Generate simple placeholder product images using Pillow.
"""
import os

# Try Pillow first, fall back to pure-bytes PNG if not available
try:
    from PIL import Image, ImageDraw, ImageFont
    HAS_PILLOW = True
except ImportError:
    HAS_PILLOW = False

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "static", "images")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Product images: (filename, bg_color_rgb, label, emoji_char)
PRODUCTS = [
    # T-Shirts
    ("tshirt1.jpg", (30, 60, 120),   "Classic Tee",    "👕"),
    ("tshirt2.jpg", (20, 20, 20),    "Graphic Tee",    "🎨"),
    ("tshirt3.jpg", (240, 240, 240), "V-Neck Tee",     "👔"),
    ("tshirt4.jpg", (100, 140, 100), "Oversized Tee",  "🌿"),
    # Jeans
    ("jeans1.jpg",  (30, 60, 130),   "Straight Jeans", "👖"),
    ("jeans2.jpg",  (20, 40, 90),    "Slim Jeans",     "🔵"),
    ("jeans3.jpg",  (15, 15, 15),    "Skinny Jeans",   "⚫"),
    ("jeans4.jpg",  (130, 170, 210), "Boyfriend Jeans","💙"),
    # Jackets
    ("jacket1.jpg", (20, 20, 20),    "Biker Jacket",   "🧥"),
    ("jacket2.jpg", (80, 100, 60),   "Puffer Jacket",  "🌿"),
    ("jacket3.jpg", (70, 100, 150),  "Denim Jacket",   "👕"),
    ("jacket4.jpg", (30, 100, 220),  "Windbreaker",    "💨"),
    # Dresses
    ("dress1.jpg",  (220, 100, 150), "Wrap Dress",     "🌸"),
    ("dress2.jpg",  (20, 20, 20),    "Cocktail Dress", "✨"),
    ("dress3.jpg",  (240, 130, 80),  "Maxi Dress",     "🌺"),
    ("dress4.jpg",  (180, 160, 100), "Shirt Dress",    "👗"),
    # Shoes
    ("shoes1.jpg",  (245, 245, 245), "White Sneakers", "👟"),
    ("shoes2.jpg",  (50, 200, 80),   "Running Shoes",  "🏃"),
    ("shoes3.jpg",  (160, 120, 60),  "Chelsea Boots",  "🥾"),
    ("shoes4.jpg",  (240, 150, 180), "Platform Shoes", "👠"),
]


def make_image_pillow(filename, bg_color, label):
    """Generate a nice-looking placeholder with Pillow."""
    W, H = 400, 500
    img = Image.new("RGB", (W, H), bg_color)
    draw = ImageDraw.Draw(img)

    # Lighter center panel
    r, g, b = bg_color
    lighter = (min(r + 40, 255), min(g + 40, 255), min(b + 40, 255))
    draw.rectangle([40, 60, W - 40, H - 80], fill=lighter, outline=(255,255,255,100), width=2)

    # Clothing icon area
    cx, cy = W // 2, H // 2 - 30
    icon_r = 80
    draw.ellipse([cx - icon_r, cy - icon_r, cx + icon_r, cy + icon_r],
                  fill=bg_color, outline=(255, 255, 255), width=2)

    # Label text
    try:
        font_lg = ImageFont.truetype("arial.ttf", 22)
        font_sm = ImageFont.truetype("arial.ttf", 14)
    except:
        font_lg = ImageFont.load_default()
        font_sm = font_lg

    # Product name
    text_color = (255, 255, 255) if sum(bg_color) < 400 else (30, 30, 30)
    bbox = draw.textbbox((0, 0), label, font=font_lg)
    tw = bbox[2] - bbox[0]
    draw.text(((W - tw) // 2, H - 65), label, fill=text_color, font=font_lg)

    # Brand watermark
    brand = "TradeWave"
    bbox2 = draw.textbbox((0, 0), brand, font=font_sm)
    bw = bbox2[2] - bbox2[0]
    muted = tuple(min(c + 60, 255) for c in bg_color)
    draw.text(((W - bw) // 2, H - 35), brand, fill=muted, font=font_sm)

    path = os.path.join(OUTPUT_DIR, filename)
    img.save(path, "JPEG", quality=85)
    return path


def make_image_bytes(filename, bg_color, label):
    """Minimal fallback: write a tiny valid JPEG placeholder."""
    # Create a simple 1x1 colored PNG fallback using raw bytes
    # Actually write a valid small JPEG using struct
    # For simplicity, copy a minimal valid JPEG
    import struct, zlib

    r, g, b = bg_color
    W, H = 400, 500

    # Build a simple PPM then save as JPEG isn't possible without Pillow
    # Instead write a valid minimal PNG
    def png_chunk(chunk_type, data):
        c = chunk_type + data
        return struct.pack('>I', len(data)) + c + struct.pack('>I', zlib.crc32(c) & 0xffffffff)

    w_bytes = struct.pack('>I', W)
    h_bytes = struct.pack('>I', H)
    ihdr_data = w_bytes + h_bytes + b'\x08\x02\x00\x00\x00'  # 8-bit RGB
    ihdr = png_chunk(b'IHDR', ihdr_data)

    # Build raw image rows (filter byte 0 + RGB row)
    row = b'\x00' + bytes([r, g, b] * W)
    raw = row * H
    compressed = zlib.compress(raw, 1)
    idat = png_chunk(b'IDAT', compressed)
    iend = png_chunk(b'IEND', b'')

    sig = b'\x89PNG\r\n\x1a\n'
    png_bytes = sig + ihdr + idat + iend

    # Save as .png but with jpg extension (browsers handle it fine for placeholders)
    path = os.path.join(OUTPUT_DIR, filename)
    with open(path, 'wb') as f:
        f.write(png_bytes)
    return path


def main():
    generated = 0
    for filename, bg_color, label, emoji in PRODUCTS:
        path = os.path.join(OUTPUT_DIR, filename)
        if os.path.exists(path):
            print(f"  [skip] {filename} already exists")
            continue
        try:
            if HAS_PILLOW:
                make_image_pillow(filename, bg_color, label)
            else:
                make_image_bytes(filename, bg_color, label)
            print(f"  [ok]   {filename}  ({label})")
            generated += 1
        except Exception as e:
            print(f"  [err]  {filename}: {e}")

    print(f"\nDone. Generated {generated} images in: {OUTPUT_DIR}")
    if not HAS_PILLOW:
        print("  (Pillow not installed — used fallback PNG placeholders)")
        print("  Install with: pip install Pillow")


if __name__ == "__main__":
    main()
