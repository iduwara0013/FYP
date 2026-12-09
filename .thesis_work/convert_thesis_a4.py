from pathlib import Path
from docx import Document
from docx.shared import Mm, Inches, Pt
from docx.enum.section import WD_ORIENT
import json

root=Path(r'D:\Final year\FYP')
src=root/'docs/Smart_Crop1_With_Test_and_ML_Appendices.docx'
out=root/'docs/Smart_Crop1_All_A4.docx'
d=Document(src)
for s in d.sections:
 landscape=s.page_width>s.page_height
 s.orientation=WD_ORIENT.LANDSCAPE if landscape else WD_ORIENT.PORTRAIT
 s.page_width=Mm(297 if landscape else 210)
 s.page_height=Mm(210 if landscape else 297)
 if landscape:
  s.top_margin=s.bottom_margin=s.left_margin=s.right_margin=Inches(.5)
resized=0
for shape in d.inline_shapes:
 if shape.width>Inches(8):
  scale=min(Inches(10.4)/shape.width,Inches(5.9)/shape.height,1)
  shape.width=round(shape.width*scale);shape.height=round(shape.height*scale);resized+=1
# Compact the headings and descriptions on the seven landscape chart pages.
on_figures=False
for p in d.paragraphs:
 if p.style.name=='Heading 2' and p.text.startswith('F.2 Synthetic dataset'):on_figures=True
 if on_figures:
  p.paragraph_format.space_before=Pt(0)
  p.paragraph_format.space_after=Pt(4 if p.text else 0)
  p.paragraph_format.line_spacing=1.05
  if p.style.name=='Normal' and p.text:
   for r in p.runs:r.font.size=Pt(10.5)
  if p.style.name=='Caption':p.paragraph_format.space_after=Pt(0)
d.save(out)
print(json.dumps({'output':str(out),'sections':len(d.sections),'images_resized':resized,'images_preserved':len(d.inline_shapes)},indent=2))
