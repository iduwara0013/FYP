from pathlib import Path
from copy import deepcopy
from zipfile import ZipFile
import hashlib,json
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches,Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from PIL import Image

ROOT=Path(r'D:\Final year\FYP')
SRC=Path(r'C:\Users\ASUS\Desktop\Smart_Crop_Forecasting_Thesis_Updated.docx')
IMAGES=Path(r'D:\Final year\sytem screens')
OUT=ROOT/'docs/Smart_Crop_Forecasting_Thesis_With_Screenshots.docx'
d=Document(SRC)
source_hash=hashlib.sha256(SRC.read_bytes()).hexdigest()
main_section=deepcopy(d.sections[-1]._sectPr)
mobile=[
 (24,'Application splash screen','AgriLanka branding and the application loading screen.'),
 (11,'Login and language selection','Email and password login with English and Sinhala language options.'),
 (23,'Farmer dashboard','Farmer profile summary, farm characteristics and the weather card.'),
 (22,'Farmer quick actions','Navigation to weather, market prices, recommendations, growing plans, prediction, the toolkit and Trade Hub.'),
 (21,'Crop recommendations and AgriBot','The recommendation screen with the conversational assistant and suggested crops.'),
 (20,'Carrot recommendation','A ranked carrot recommendation with yield, revenue, demand and supply gap, and factor breakdown.'),
 (19,'Tomato recommendation','A ranked tomato recommendation with factor scores and an explanation of the result.'),
 (18,'Cultivation plan setup','Crop-plan inputs for land area, location, irrigation, planting date, duration, plot name, soil type and seed variety.'),
 (10,'Cultivation plan overview','The saved carrot plan showing expected harvest, progress, the next activity and plot details.'),
 (8,'Activities for today','The Today tab showing the scheduled ground-preparation activity.'),
 (9,'Cultivation activity timeline','The timeline from ground preparation and seed checks to fertilizer, planting and irrigation checks.'),
 (12,'Yield prediction form','The prediction screen with farm context and crop, season and region inputs.'),
 (17,'Weather details','The location-based weather display with temperature, humidity, wind speed and coordinates.'),
 (16,'Farmer profile','The farmer account, contact details and farm-profile information.'),
 (15,'Notification centre','Notification totals, categories and recent updates as displayed in the captured interface.'),
 (14,'Account and appearance settings','Account settings and the Light, Dark and System appearance choices.'),
 (13,'Language and notification preferences','Language choices, notification switches and application settings.'),
 (7,'Farmer toolkit','The toolkit navigation for farm records, calendar, alerts, finance, inventory and other tools.'),
 (6,'Farmer Trade Hub empty state','The My harvests tab when no active harvest listings are available.'),
 (5,'Agreed trade records','The Agreed tab showing recorded tomato trade entries.'),
 (4,'Buyer dashboard','The buyer account summary and weather display.'),
 (3,'Buyer quick actions','Buyer navigation for farmer discovery, requirements, purchase history and saved farmers.'),
 (2,'People directory','The searchable directory displaying buyer and farmer profile cards.'),
 (1,'Buyer marketplace empty state','The Trade Hub marketplace when no harvest listings are available.'),
]
admin=[
 ('104831','Administration overview','The admin overview with user counts, active crop plans, market entries and service-status information.'),
 ('104838','Administration farmer records','The farmer search and record table in the administration console.'),
 ('104846','Administration buyer records','The buyer search and record table in the administration console.'),
 ('104851','Administration crop plans','The administration table showing saved crop plans, crops, seasons, areas and statuses.'),
 ('104857','Administration prediction records','The administration table showing prediction records and displayed yield values.'),
 ('104904','Administration market prices','Market selection, bulletin filters, price summaries, bulletin archives and market comparisons.'),
]
items=[(IMAGES/f'photo_{n}_2026-10-26_11-24-32.jpg',title,desc,False) for n,title,desc in mobile]
items += [(IMAGES/f'Screenshot 2026-10-26 {stamp}.png',title,desc,True) for stamp,title,desc in admin]
assert len(items)==30 and len({p for p,_,_,_ in items})==30
assert all(p.exists() for p,_,_,_ in items)

# Replace Appendix B only, including the old placeholder boxes and their captions.
start=next(p for p in d.paragraphs if p.style.name=='Heading 1' and p.text.startswith('APPENDIX B '))
end=next(p for p in d.paragraphs if p.style.name=='Heading 1' and p.text.startswith('APPENDIX C '))
node=start._p
while node is not end._p:
    after=node.getnext();node.getparent().remove(node);node=after
anchor=end
def para(text='',style='Normal'):
    return anchor.insert_paragraph_before(text,style)

def section_end(landscape=False,first=False):
    p=para()
    p.paragraph_format.space_before=Pt(0);p.paragraph_format.space_after=Pt(0);p.paragraph_format.line_spacing=Pt(1)
    p.add_run().font.size=Pt(1)
    sp=deepcopy(main_section)
    kind=sp.find(qn('w:type'))
    if kind is None:kind=OxmlElement('w:type');sp.insert(0,kind)
    kind.set(qn('w:val'),'nextPage')
    num=sp.find(qn('w:pgNumType'))
    if num is not None and not first:num.attrib.pop(qn('w:start'),None)
    if landscape:
        sz=sp.find(qn('w:pgSz'));sz.set(qn('w:w'),'23818');sz.set(qn('w:h'),'16838');sz.set(qn('w:orient'),'landscape')
        mar=sp.find(qn('w:pgMar'))
        for side in ['top','bottom','left','right']:mar.set(qn('w:'+side),'936')
    p._p.get_or_add_pPr().append(sp)

title=para('APPENDIX B  APPLICATION SCREENSHOTS','Heading 1')
title.paragraph_format.page_break_before=True
title.paragraph_format.keep_with_next=True
intro=para('This appendix contains 30 application screenshots supplied on 26 October 2026. They show the farmer and buyer interfaces, crop recommendations, cultivation planning and the administration console. The images are retained as captured; displayed values and status labels describe those interface states and are not independent evidence of prediction accuracy, notification delivery or market impact.')
intro.paragraph_format.space_after=Pt(8)

manifest=[]
for i,(path,title,desc,landscape) in enumerate(items,1):
    if i==25:
        # End the original portrait main section, preserving its page-one start.
        section_end(first=True)
    h=para(f'B.{i} {title}','Heading 3')
    h.paragraph_format.page_break_before=(i>1 and i!=25)
    h.paragraph_format.keep_with_next=True
    h.paragraph_format.space_before=Pt(0);h.paragraph_format.space_after=Pt(6)
    explanation=para(desc)
    explanation.paragraph_format.keep_with_next=True
    explanation.paragraph_format.line_spacing=1.1
    explanation.paragraph_format.space_after=Pt(8)
    for r in explanation.runs:r.font.size=Pt(10)
    image=para()
    image.alignment=WD_ALIGN_PARAGRAPH.CENTER
    image.paragraph_format.space_after=Pt(5)
    image.paragraph_format.space_before=Pt(0)
    image.paragraph_format.line_spacing=1
    image.paragraph_format.keep_with_next=True
    with Image.open(path) as im:w,ht=im.size
    if landscape:
        maxw,maxh=15.1,8.75
    else:
        maxw,maxh=4.25,(7.55 if i==1 else 8.65)
    width=min(maxw,maxh*w/ht)
    shape=image.add_run().add_picture(str(path),width=Inches(width))
    docpr=shape._inline.docPr
    docpr.set('descr',f'{title}. {desc}')
    cap=para(f'Figure B.{i}  {title}','Caption')
    cap.alignment=WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.keep_with_next=False
    cap.paragraph_format.space_before=Pt(0);cap.paragraph_format.space_after=Pt(0)
    for r in cap.runs:r.font.name='Times New Roman';r.font.size=Pt(10);r.font.color.rgb=RGBColor(0,0,0)
    manifest.append({'figure':f'B.{i}','title':title,'source':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
section_end(landscape=True)
# Continue Arabic numbering after the landscape pages rather than restarting.
num=d.sections[-1]._sectPr.find(qn('w:pgNumType'))
if num is not None:num.attrib.pop(qn('w:start'),None)

# Rebuild only the Appendix B entries in the existing list of figures.
old_entries=[p for p in d.paragraphs if p.style.name=='Normal' and p.text.startswith('Figure B.')]
assert len(old_entries)==12
first=old_entries[0]
for i,(_,title,_,_) in enumerate(items,1):first.insert_paragraph_before(f'Figure B.{i}  {title}','Normal')
for p in old_entries:p._p.getparent().remove(p._p)

replacements={
 'screenshot spaces, source excerpts':'screenshots, source excerpts',
 "The author will add screenshots in Appendix B. Each space identifies the screen and what it should show. The images demonstrate a visible state; automated checks provide more direct evidence for date handling, language changes and interaction behaviour.":"Appendix B presents 30 supplied screenshots of the farmer, buyer and administration interfaces. Each figure identifies the screen and its visible function. The images demonstrate a visible state; automated checks provide more direct evidence for date handling, language changes and interaction behaviour.",
 "Appendix B leaves spaces for the author's chosen current screenshots.":"Appendix B presents the supplied screenshots of the current interfaces.",
}
for p in d.paragraphs:
    text=p.text
    for old,new in replacements.items():text=text.replace(old,new)
    if text!=p.text:
        # Preserve paragraph properties and direct run formatting.
        props=deepcopy(p.runs[0]._r.rPr) if p.runs and p.runs[0]._r.rPr is not None else None
        for element in list(p._p):
            if element.tag in (qn('w:r'),qn('w:hyperlink')):p._p.remove(element)
        run=p.add_run(text)
        if props is not None:run._r.insert(0,props)

d.save(OUT)
assert hashlib.sha256(SRC.read_bytes()).hexdigest()==source_hash
check=Document(OUT);original=Document(SRC)
assert len(check.inline_shapes)==len(original.inline_shapes)+30
assert [p.text for p in original.paragraphs if p.style.name=='Code']==[p.text for p in check.paragraphs if p.style.name=='Code']
with ZipFile(SRC) as before,ZipFile(OUT) as after:
    hashes=lambda z:{hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if n.startswith('word/media/') and not n.endswith('/')}
    original_media=hashes(before);new_media=hashes(after)
    assert original_media <= new_media
    assert all(item['sha256'] in new_media for item in manifest)
audit={'source':str(SRC),'source_sha256':source_hash,'output':str(OUT),'screenshots':manifest,'source_images_preserved':True,'source_code_preserved':True}
(ROOT/'.thesis_work/complete/screenshots_audit.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
print('Saved',OUT)
print('Added all 30 original screenshot files; original diagrams and code preserved.')
