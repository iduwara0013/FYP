from docx import Document
from docx.oxml.ns import qn
d=Document('docs/Smart_Crop1_All_A4.docx')
print('SECTIONS',len(d.sections))
for i,p in enumerate(d.paragraphs):
 if p._p.pPr is not None and p._p.pPr.find(qn('w:sectPr')) is not None: print('SECTION END',i,p.text[:80])
for i,t in enumerate(d.tables):
 print('TABLE',i,len(t.rows),len(t.columns),' | '.join(c.text[:70] for c in t.rows[0].cells))
