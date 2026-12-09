from pathlib import Path
from copy import deepcopy
import re, hashlib, json
from zipfile import ZipFile
from collections import Counter
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

root=Path(r'D:\Final year\FYP')
source=Path(r'C:\Users\ASUS\Desktop\Smart_Crop1.docx')
output=root/'docs/Smart_Crop1_Updated.docx'
doc=Document(source)
before_hash=hashlib.sha256(source.read_bytes()).hexdigest()
before_refs=[p.text for p in doc.paragraphs if p.style.name=='Reference']
before_code=[p.text for p in doc.paragraphs if p.style.name=='Code']
before_images=len(doc.inline_shapes)
def replace(p,text):
    rpr=deepcopy(p.runs[0]._r.rPr) if p.runs and p.runs[0]._r.rPr is not None else None
    for child in list(p._p):
        if child.tag in (qn('w:r'),qn('w:hyperlink')):p._p.remove(child)
    run=p.add_run(text)
    if rpr is not None:run._r.insert(0,rpr)

removed=0
for p in list(doc.paragraphs):
    t=p.text
    if re.match(r'^Figure E\.\d+',t):
        p._p.getparent().remove(p._p);removed+=1;continue
    if 'RQ4:' in t and p.style.name=='Normal':
        replace(p,'• RQ4: To what extent does AgriLanka meet its functional and technical requirements, based on model evaluation and software testing?')
    if t.startswith('This model shows conceptual entities and service responsibilities.'):
        replace(p,'This model shows conceptual entities and service responsibilities.')
    # Keep all existing table references synchronized with the new Table 6.2.
    if not p.style.name.startswith('toc'):
        for old,new in [('6.4','6.5'),('6.3','6.4'),('6.2','6.3')]:
            token='Table '+old
            if token in p.text:
                replace(p,p.text.replace(token,'Table '+new));break

anchor=next(p for p in doc.paragraphs if p.style.name=='Heading 2' and p.text=='6.2 Results')
heading=anchor.insert_paragraph_before('6.1.1 Requirements Traceability',style='Heading 3')
intro=anchor.insert_paragraph_before('Table 6.2 maps the functional requirements in Table 4.1 to the verification evidence already reported in this thesis. It does not report a new test run. Reported pass means the relevant component check is recorded as passed; partial means only part of the requirement is covered. Not recorded means no completed result is documented for the full scenario, and must not be treated as a pass.',style='Normal')
caption=anchor.insert_paragraph_before('Table 6.2  Requirements traceability and recorded evidence',style='Caption')
caption.paragraph_format.keep_with_next=True
rows=[
['FR01','Sign in and load the selected farmer or buyer profile.','Load the matching role profile and restrict access to authorised records.','No completed role/profile or server-authorization test result is reported. Source discussion: Sections 5.3.1 and 6.3.3.','Not recorded'],
['FR02','Submit valid farm inputs for production and price prediction.','Return production and price with units and source information.','Table 6.4 reports saved-model holdout metrics, not an end-to-end API pass. No completed live request result is recorded.','Partial'],
['FR03','Calculate crop scores using fixed factors and demand gaps.','Return repeatable bounded scores and factor values.','Table 6.1 records six scoring tests passed; Section 6.2.2 covers gaps, competition, bounds and the ceiling of 95. Full live ranking is not established.','Partial'],
['FR04','Confirm a crop plan and reopen the cultivation screen.','Retain one saved plan without duplication.','The cultivation interaction checks are reported as passed in Table 6.1. Section 6.2.1 describes confirmation and duplicate-prevention checks.','Reported pass'],
['FR05','Complete or postpone a task and change the planting date.','Move pending tasks while retaining task identity and completed history.','Table 6.1 reports calendar and interaction checks passed. Section 6.2.1 records rescheduling, completion, quantity and postponement checks.','Reported pass'],
['FR06','Review an activity with missing, stale or heavy-rain weather data.','Show date-specific advice, missing-data warnings and local fertilizer guidance needs.','Sections 6.1 and 6.2.1 describe weather-rule checks and representative cases in Table 6.3. Agronomic effectiveness is not evaluated.','Partial'],
['FR07','Check a pending reminder and open its linked activity.','Identify the correct plan/activity and avoid obsolete reminders.','Date/phase checks are described, but the current Spring run was interrupted (Table 6.1). Native push receipt and the complete reminder/deep-link scenario are not verified.','Partial'],
['FR08','Review a buyer requirement or listing and use the trade workflow.','Retain counterpart details and the correct workflow state.','Sections 5.3.7 and Appendix B describe interfaces. No completed end-to-end buyer/trade test result is reported.','Not recorded'],
['FR09','Switch English/Sinhala in forms and cultivation tabs.','Translate visible labels and errors without changing canonical options.','Table 6.1 reports 68 component scenarios and 31 canonical options passed, plus interaction checks across six bilingual tabs.','Reported pass'],
]
table=doc.add_table(rows=1,cols=5)
table.autofit=False
widths=[.48,1.35,1.4,3.05,.8]
for grid,width in zip(table._tbl.tblGrid.gridCol_lst,widths):grid.set(qn('w:w'),str(round(width*1440)))
for cell,width,title in zip(table.rows[0].cells,widths,['ID','Test scenario','Expected result','Recorded result and evidence','Status']):
    cell.width=Inches(width);cell.text=title
for row in rows:
    cells=table.add_row().cells
    for c,w,text in zip(cells,widths,row):c.width=Inches(w);c.text=text
for j,row in enumerate(table.rows):
    trpr=row._tr.get_or_add_trPr()
    trpr.append(OxmlElement('w:cantSplit'))
    if j==0:trpr.append(OxmlElement('w:tblHeader'))
    for c in row.cells:
        tcpr=c._tc.get_or_add_tcPr()
        sh=OxmlElement('w:shd');sh.set(qn('w:fill'),'E7E6E6' if j==0 else ('F5F7F8' if j%2==0 else 'FFFFFF'));tcpr.append(sh)
        margins=OxmlElement('w:tcMar')
        for side in ['top','left','bottom','right']:
            el=OxmlElement('w:'+side);el.set(qn('w:w'),'75');el.set(qn('w:type'),'dxa');margins.append(el)
        tcpr.append(margins)
        va=OxmlElement('w:vAlign');va.set(qn('w:val'),'center');tcpr.append(va)
        for p in c.paragraphs:
            p.alignment=0
            p.paragraph_format.space_after=Pt(2)
            p.paragraph_format.space_before=Pt(0)
            p.paragraph_format.line_spacing=1.05
            for r in p.runs:
                r.font.name='Times New Roman';r.font.size=Pt(9.5);r.font.bold=j==0;r.font.color.rgb=RGBColor(0,0,0)
borders=OxmlElement('w:tblBorders')
for name in ['top','left','bottom','right','insideH','insideV']:
    e=OxmlElement('w:'+name);e.set(qn('w:val'),'single');e.set(qn('w:sz'),'4');e.set(qn('w:color'),'D9D9D9');borders.append(e)
table._tbl.tblPr.append(borders)
anchor._p.addprevious(table._tbl)
# Add the caption to the existing static table list.
list_anchor=next(p for p in doc.paragraphs if p.style.name=='Normal' and p.text.startswith('Table 6.3  Representative'))
list_anchor.insert_paragraph_before('Table 6.2  Requirements traceability and recorded evidence',style='Normal')
# Keep the concluding appendix readable without a two-line spillover page.
in_appendix_d=False
for p in doc.paragraphs:
    if p.style.name=='Heading 1' and p.text.startswith('APPENDIX D'):in_appendix_d=True
    if in_appendix_d and p.style.name=='Normal':
        p.paragraph_format.line_spacing=1.15
        p.paragraph_format.space_after=Pt(6)
assert len(doc.inline_shapes)==before_images
assert [p.text for p in doc.paragraphs if p.style.name=='Reference']==before_refs
assert [p.text for p in doc.paragraphs if p.style.name=='Code']==before_code
assert not any('Appendix E' in p.text or re.match(r'^Figure E\.',p.text) for p in doc.paragraphs)
doc.save(output)
assert hashlib.sha256(source.read_bytes()).hexdigest()==before_hash
print(json.dumps({'output':str(output),'images_preserved':before_images,'stale_figure_entries_removed':removed,'references_preserved':len(before_refs),'code_paragraphs_preserved':len(before_code),'table_count':len(doc.tables),'source_unchanged':True},indent=2))
