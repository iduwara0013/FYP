from pathlib import Path
from copy import deepcopy
import hashlib,json
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT

root=Path(r'D:\Final year\FYP')
src=root/'docs/Smart_Crop_Forecasting_Thesis_Existing_Systems.docx'
out=root/'docs/Smart_Crop_Forecasting_Thesis_Comparison_Matrix.docx'
d=Document(src)
anchor=next(p for p in d.paragraphs if p.text=='2.4.6 Implications for AgriLanka' and p.style.name=='Heading 3')
cols=['Feature / Attribute','Agro-Genius\n(SL, 2019)','APDSS\n(SL, 2014)','FAO/GIEWS\n(Global)','eSagu\n(India)','IBM Watson Agriculture','CCAFS Tools\n(CGIAR)','CropWatch\n(China/FAO)','DSSAT\n(USA)','AquaCrop\n(FAO)','APSIM\n(Australia)','Google Earth Engine','Plantix\n(Germany)','aWhere Platform']
groups=[
('General Information',[
('Developer',['SLIIT, SL','De Silva et al., SL','FAO / UN','IIIT Hyderabad','IBM Corp.','CGIAR','CARSIAE / FAO','IBSNAT / USDA','FAO','APSRU, Australia','Google LLC','Praxis AI, Germany','aWhere Inc., USA']),
('Platform',['Mobile + Cloud','Server / Data WH','Web','Web + SMS + Kiosk','IBM Cloud','Web','Web + Desktop','Desktop / Web','Web','Desktop / CLI','Cloud / API','Mobile','Cloud API + Web']),
('Target Region',['Sri Lanka','Dry Zone, SL','Global','India','Global (comm.)','Global / South Asia','Global','Global','Global','Global','Global','Global','Global']),
('Year Introduced',['2019','2014','1975+','2004','2016','2011','2000','1989','2009','1991','2010','2018','2006'])]),
('Forecasting Capabilities',[
('Crop Yield Prediction','Y P N N Y P Y Y Y Y P N Y'.split()),
('Market Price Forecasting','Y N P N P N N N N N N N Y'.split()),
('Demand-Side Analysis','N N N N N N N N N N N N N'.split()),
('Supply-Demand Integration','N P N N N N N N N N N N N'.split()),
('Seasonal Forecasting','Y Y Y N Y Y Y Y Y Y P N Y'.split()),
('Short-Term Price Forecast','Y N P N P N N N N N N N Y'.split())]),
('Models and Algorithms',[
('ARIMA / Time-Series','Y Y N N N N N N N N N N Y'.split()),
('Random Forest','Y N N N P N N N N N N N Y'.split()),
('LSTM / Deep Learning','Y N N N Y N N N N N N P N'.split()),
('Regression Models','Y Y N N Y N Y Y Y Y N N Y'.split()),
('Process-Based Simulation','N N N N N Y Y Y Y Y N N N'.split()),
('Ensemble / Hybrid ML','N N N N Y N N N N N N N N'.split()),
('Optimization Algorithm',['Lin. Prog.','Knapsack','N','N','AI-driven','Scenario','N','N','N','N','N','N','N'])]),
('Data Inputs',[
('Climate / Weather Data','N Y Y N Y Y Y Y Y Y Y N Y'.split()),
('Soil Data Integration','N N P Y Y Y Y Y Y Y Y N Y'.split()),
('Remote Sensing / Satellite','N N Y N P Y Y N N N Y N N'.split()),
('Market / Price Data','Y N P N P N N N N N N N Y'.split()),
('Historical Yield Data','Y Y Y N Y Y Y Y Y Y N N Y'.split())]),
('Access and Deployment',[
('Farmer-Accessible UI','Y N N Y N N N N N N N Y N'.split()),
('Multi-Stakeholder Dashboard','N N P N P N P N N N N N P'.split()),
('Mobile Support','Y N N Y P N N N N N N Y N'.split()),
('Cloud-Based','Y N P P Y N P N N N Y Y Y'.split()),
('API / Integration Support','N N P N Y N N N N N Y Y Y'.split()),
('Open / Low-Cost','Y Y Y Y N Y P Y Y Y P N N'.split()),
('Sri Lanka Context','Y Y N N N N N N N N N N N'.split())]),
('Key Limitation',[
('Main Limitation',['No demand integration','Dry zone only; outdated','Too coarse for district level','Reactive; not predictive','High cost; not SL context','Long-term only; no market','Global scale; no market data','Complex setup; no market','Water focus; no market data','Technical; no market / price','No forecasting models built-in','Pest focus; no yield / price','Commercial; costly API'])])]
assert all(len(values)==13 for _,rows in groups for _,values in rows)

def p(text,style='Normal'):
    a=anchor.insert_paragraph_before(text,style)
    return a

def boundary(landscape=False):
    a=p('');a.paragraph_format.space_after=Pt(0);a.paragraph_format.space_before=Pt(0)
    a.paragraph_format.line_spacing=Pt(1);a.add_run().font.size=Pt(1)
    sp=deepcopy(d.sections[-1]._sectPr)
    typ=sp.find(qn('w:type'))
    if typ is None:typ=OxmlElement('w:type');sp.insert(0,typ)
    typ.set(qn('w:val'),'nextPage')
    pg=sp.find(qn('w:pgNumType'))
    if pg is not None and landscape:pg.attrib.pop(qn('w:start'),None)
    if landscape:
        sz=sp.find(qn('w:pgSz'));sz.set(qn('w:w'),'23818');sz.set(qn('w:h'),'16838');sz.set(qn('w:orient'),'landscape')
        mar=sp.find(qn('w:pgMar'))
        for k in ['top','bottom','left','right']:mar.set(qn('w:'+k),'936')
    a._p.get_or_add_pPr().append(sp)

boundary(False)
title=p('Table 2.5  Detailed feature comparison of existing technologies and systems','Caption')
title.paragraph_format.keep_with_next=True
note=p('Source: author-supplied comparison matrix. Values are reproduced as supplied and are not independently validated. See Tables 2.2 to 2.4 for the source-checked review. Legend: ✓ = supported; ✗ = not supported; Partial = partial support, as classified in the supplied matrix. The comparison uses A3 landscape pages to keep all 13 systems visible.')
for r in note.runs:r.font.size=Pt(10)
note.paragraph_format.space_after=Pt(8);note.paragraph_format.line_spacing=1.05

def make_table(part,section_groups):
    if part>1:
        lead=p('Table 2.5  Detailed feature comparison continued','Caption');lead.paragraph_format.page_break_before=True;lead.paragraph_format.keep_with_next=True
    t=d.add_table(rows=1,cols=14);anchor._p.addprevious(t._tbl)
    t.autofit=False;t.alignment=WD_TABLE_ALIGNMENT.CENTER
    widths=[1.48]+[(16.54-1.3-1.48)/13]*13
    for c,w in zip(t.columns,widths):c.width=Inches(w)
    values=[('header',cols)]
    for name,rows in section_groups:
        values.append(('group',[name]+['']*13))
        values.extend(('body',[label]+[{'Y':'✓','N':'✗','P':'Partial'}.get(v,v) for v in data]) for label,data in rows)
    for ri,(kind,items) in enumerate(values):
        row=t.rows[0] if ri==0 else t.add_row()
        trpr=row._tr.get_or_add_trPr();trpr.append(OxmlElement('w:cantSplit'))
        if kind=='header':trpr.append(OxmlElement('w:tblHeader'))
        for ci,(c,w,txt) in enumerate(zip(row.cells,widths,items)):
            c.width=Inches(w);c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            c.text=txt
            fill='225D9A' if kind=='header' else '2E75B6' if kind=='group' else 'D0D3D6' if items[0]=='Year Introduced' else ('EDF4FA' if ri%2==0 else 'FFFFFF')
            sh=OxmlElement('w:shd');sh.set(qn('w:fill'),fill);c._tc.get_or_add_tcPr().append(sh)
            for a in c.paragraphs:
                a.alignment=WD_ALIGN_PARAGRAPH.LEFT if ci==0 or kind=='group' else WD_ALIGN_PARAGRAPH.CENTER
                a.paragraph_format.space_before=Pt(2);a.paragraph_format.space_after=Pt(2);a.paragraph_format.line_spacing=1.05
                a.paragraph_format.keep_with_next=kind in ('header','group')
                for r in a.runs:
                    r.font.name='Times New Roman';r.font.size=Pt(10)
                    r.font.bold=(kind in ('header','group') or ci==0 or txt=='Partial')
                    color='FFFFFF' if kind in ('header','group') else '008000' if txt=='✓' else 'C00000' if txt=='✗' else '9C6500' if txt=='Partial' else '000000'
                    r.font.color.rgb=RGBColor.from_string(color)
                    if txt in ('✓','✗'):r.font.name='Segoe UI Symbol';r.font.size=Pt(12)
        if kind=='group':
            # Keep the coloured category bar across the matrix, as in the reference.
            for a in row.cells[0].paragraphs:
                for r in a.runs:r.font.size=Pt(10)
    pr=t._tbl.tblPr
    borders=OxmlElement('w:tblBorders')
    for edge in ['top','bottom','left','right','insideH','insideV']:
        b=OxmlElement('w:'+edge);b.set(qn('w:val'),'single');b.set(qn('w:sz'),'4');b.set(qn('w:color'),'C3CBD3');borders.append(b)
    pr.append(borders)
    mar=OxmlElement('w:tblCellMar')
    for side in ['top','bottom','left','right']:
        v=OxmlElement('w:'+side);v.set(qn('w:w'),'65');v.set(qn('w:type'),'dxa');mar.append(v)
    pr.append(mar)
    return t

make_table(1,groups[:2]);make_table(2,groups[2:4]);make_table(3,groups[4:])
boundary(True)
# The original final section remains portrait and preserves the rest of the thesis.
final_num=d.sections[-1]._sectPr.find(qn('w:pgNumType'))
if final_num is not None:final_num.attrib.pop(qn('w:start'),None)
list_anchor=next(p for p in d.paragraphs if p.style.name=='Normal' and p.text.startswith('Table 3.1'))
list_anchor.insert_paragraph_before('Table 2.5  Detailed feature comparison of existing technologies and systems','Normal')
d.save(out)
check=Document(out)
assert len(check.tables)==len(Document(src).tables)+3
assert [x.text for x in check.paragraphs if x.style.name=='Code']==[x.text for x in Document(src).paragraphs if x.style.name=='Code']
print(out)
print('Matrix: 13 systems,',sum(len(rows) for _,rows in groups),'attributes, 6 categories, 3 landscape panels')
