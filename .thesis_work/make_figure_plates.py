from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

src = Path(r"D:\Final year\ss")
out = Path(r"D:\Final year\FYP\.thesis_work\figures")
out.mkdir(parents=True, exist_ok=True)

font_path = Path(r"C:\Windows\Fonts\cambria.ttc")
try:
    font = ImageFont.truetype(str(font_path), 34)
except OSError:
    font = ImageFont.load_default()

def make_plate(name, items):
    cell_w, cell_h = 620, 1180
    canvas = Image.new("RGB", (cell_w * len(items), cell_h + 70), "white")
    draw = ImageDraw.Draw(canvas)
    for i, (filename, label) in enumerate(items):
        image = Image.open(src / filename).convert("RGB")
        image.thumbnail((cell_w - 35, cell_h - 35), Image.Resampling.LANCZOS)
        x = i * cell_w + (cell_w - image.width) // 2
        y = (cell_h - image.height) // 2
        canvas.paste(image, (x, y))
        box = draw.textbbox((0, 0), label, font=font)
        tx = i * cell_w + (cell_w - (box[2] - box[0])) // 2
        draw.text((tx, cell_h + 12), label, fill="black", font=font)
    canvas.save(out / name, quality=95)

make_plate("farmer_interfaces.jpg", [
    ("photo_7_2026-08-05_09-40-38.jpg", "(a) Farmer dashboard"),
    ("photo_9_2026-08-05_09-40-38.jpg", "(b) Yield form"),
    ("photo_12_2026-08-05_09-40-38.jpg", "(c) Prediction result"),
])
make_plate("market_interfaces.jpg", [
    ("photo_2_2026-08-05_09-40-38.jpg", "(a) HARTI prices"),
    ("photo_11_2026-08-05_09-40-38.jpg", "(b) Price details"),
    ("photo_4_2026-08-05_09-40-38.jpg", "(c) Live weather"),
])
make_plate("buyer_interfaces.jpg", [
    ("photo_14_2026-08-05_09-40-38.jpg", "(a) Buyer dashboard"),
    ("photo_13_2026-08-05_09-40-38.jpg", "(b) Buyer actions"),
    ("photo_15_2026-08-05_09-40-38.jpg", "(c) People directory"),
])
print(out)
