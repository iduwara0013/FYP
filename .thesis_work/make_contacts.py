from pathlib import Path
from PIL import Image, ImageDraw

src = Path(r"D:\Final year\FYP\.thesis_work\final-render")
out = Path(r"D:\Final year\FYP\.thesis_work\contact-sheets")
out.mkdir(parents=True, exist_ok=True)
pages = sorted(src.glob("page-*.png"))
for start in range(0, len(pages), 4):
    batch = pages[start:start + 4]
    thumbs = []
    for p in batch:
        im = Image.open(p).convert("RGB")
        im.thumbnail((800, 1120), Image.Resampling.LANCZOS)
        thumbs.append((p, im.copy()))
    sheet = Image.new("RGB", (1640, 2300), "#d0d0d0")
    draw = ImageDraw.Draw(sheet)
    for j, (p, im) in enumerate(thumbs):
        x = 20 + (j % 2) * 810
        y = 45 + (j // 2) * 1130
        sheet.paste(im, (x, y))
        draw.text((x, 15 + (j // 2) * 1130), p.stem, fill="black")
    sheet.save(out / f"contact-{start//4+1:02d}.jpg", quality=92)
print(f"pages={len(pages)} sheets={(len(pages)+3)//4}")
