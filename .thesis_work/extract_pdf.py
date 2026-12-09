from pathlib import Path
from pypdf import PdfReader

source = Path(r"D:\Final year\D.BIT.23.0033 HMPI Dissanyaka.pdf")
target = Path(r"D:\Final year\FYP\.thesis_work\dissanyaka.txt")
reader = PdfReader(source)
text = "\n\n".join(f"===== PAGE {i + 1} =====\n{page.extract_text() or ''}" for i, page in enumerate(reader.pages))
target.write_text(text, encoding="utf-8")
print(f"pages={len(reader.pages)} chars={len(text)} target={target}")
