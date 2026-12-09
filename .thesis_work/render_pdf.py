from pathlib import Path
import fitz

pdf_path = Path(r"D:\Final year\FYP\.thesis_work\final-render.pdf")
out = Path(r"D:\Final year\FYP\.thesis_work\final-render")
out.mkdir(parents=True, exist_ok=True)
pdf = fitz.open(pdf_path)
matrix = fitz.Matrix(1.35, 1.35)
for i, page in enumerate(pdf):
    pix = page.get_pixmap(matrix=matrix, alpha=False)
    pix.save(out / f"page-{i+1:02d}.png")
print(f"pages={len(pdf)} output={out}")
