from pathlib import Path
from copy import deepcopy
from io import BytesIO
from collections import Counter
import re,json,hashlib
from docx import Document
from docx.shared import Inches,Pt,Mm,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH
from PIL import Image

root=Path.cwd(); work=root/'.thesis_work/supervisor'
src=root/'docs/Smart_Crop1_All_A4.docx'; out=root/'docs/Smart_Crop1_Supervisor_Revised.docx'
d=Document(src); original=list(d.paragraphs)
body_section_template=deepcopy(d.sections[1]._sectPr)
refs=[p.text for p in original if p.style.name=='Reference']
code=[p.text for p in original if p.style.name=='Code']
image_hashes=Counter(hashlib.sha256(s._inline.graphic.graphicData.pic.blipFill.blip.embed.encode()).hexdigest() for s in [])
media_before={hashlib.sha256(rel.target_part.blob).hexdigest() for rel in d.part.rels.values() if 'image' in rel.reltype}
changes={}
def settext(p,text):
 # Body prose has no inline images or fields. Preserve its paragraph and first-run formatting.
 assert not p._p.xpath('.//w:drawing')
 pr=deepcopy(p.runs[0]._r.rPr) if p.runs and p.runs[0]._r.rPr is not None else None
 p.clear();r=p.add_run(text)
 if pr is not None:r._r.insert(0,pr)
def remove(p):
 if p._p.getparent() is not None:p._p.getparent().remove(p._p)
for line in (work/'rewrites.txt').read_text(encoding='utf-8').splitlines():
 idx,text=line.split('|',1);idx=int(idx);changes[idx]={'before':original[idx].text,'after':text}
 if text:settext(original[idx],text)
 else:remove(original[idx])

extra={
493:'The service calculates gross revenue by multiplying estimated production by estimated price. The optional blend changes the price input and its source metadata.',
496:'The service ranks catalog crops eligible for the selected season. For each crop, it retrieves production, price, weather, planned-supply and demand-proxy inputs. Source failures are handled at the integration boundary, and returned values carry a source status.',
546:'Both baseline XGBoost pipelines use 400 estimators, maximum depth 6, learning rate 0.05 and random_state 42. Serialized preprocessing and feature metadata support inference consistency. Appendix C provides the training excerpts; Chapter 6 and Appendix F report the saved-model results.',
689:'Intended postcondition: The notification event carries the plan and activity identifiers for navigation. Scenario E21 specifies the unexecuted device and activity-navigation check.',
705:'This appendix presents 30 screenshots supplied on 26 October 2026, arranged two per A4 page. Each caption identifies the recorded interface state. Chapters 5 and 6 cite the screens relevant to implementation and evaluation.',
615:'The implementation connects production and price pipelines, explicit ranking factors and persistent cultivation plans. The cultivation workflow covers ground preparation, planting, fertilizer checkpoints, weather guidance, task completion and harvest closure. Component checks support the calendar and state behaviours specified in Appendix E. Reminder records include plan and activity identifiers for the intended navigation route specified in E21.',
618:'The contribution is an integrated design connecting numerical prediction, explicit crop-ranking rules and trackable cultivation records. The code includes active-plan aggregation as a proposed input to recommendations, with an acceptance scenario described in Section 7.5.',
}
for i,t in extra.items():settext(original[i],t)

# Consolidate limitations in one location, retaining detailed test status in the evidence appendices.
limitations=[
('Evaluation coverage','The full Python suite and the targeted Maven run in the earlier verification session were interrupted. The later scoring, cultivation and translation component checks completed, and the Spring results cited in Appendix E are stored unit-test reports. Live authenticated role workflows, the complete prediction-service chain and buyer-trade integration have no completed end-to-end results. E21 was not executed, so native push receipt and navigation to a particular activity remain unverified. Component harnesses and screenshots show selected software states, rather than complete deployed behaviour. Hardware benchmarking, load, latency, uptime and penetration-testing results are also unavailable.'),
('Agronomic interpretation','Weather guidance uses practical thresholds and a short forecast window rather than a calibrated crop-water model. Field conditions can differ from an external forecast. Fertilizer checkpoints and the numerical fertilizer default require local agronomic interpretation; the default is a prediction input rather than an application prescription. Task progress records user actions, not measured crop growth or biological effectiveness. Gross revenue excludes production costs, transport, unsold quantities and other deductions.'),
('Deployment and usability','Public deployment requires verified bearer-token identity, server-side role and ownership enforcement, appropriate CORS and HTTPS configuration, hardened Firestore rules, rate limits and protected secrets. A supplied farmer identifier is insufficient identity assurance. HARTI ingestion depends on public availability and bulletin layouts, and optional providers add availability dependencies. Complete multi-device offline conflict resolution remains unfinished. Translation and screen checks do not measure comprehension or accessibility among representative users; no completed post-pilot usability, adoption, income or market-impact results are available. Payment settlement, binding commodity contracts, validated disease diagnosis, national policy simulation and long-term climate downscaling are outside the scope.'),
('Design and reproducibility','Some retained diagrams contain earlier SQL, ARIMA, Google Maps and confidence-loop concepts. Current storage uses Firestore and baseline inference uses saved XGBoost artifacts; a diagram label is not evidence of a deployed component or a calibrated probability. The optional HARTI promotion rule compares stored MAEs that may cover different periods. The model loader emitted a compatibility warning during reproduction, although the reported metrics were reproduced. These factors, together with synthetic-data assumptions, proxy definitions and incomplete integration, limit internal, construct and external validity.')]
anchor=original[623]
for label,txt in limitations:
 p=anchor.insert_paragraph_before(style='Normal');r=p.add_run(label+'. ');r.bold=True;p.add_run(txt)

# Remove the heading copies of captions, keeping each actual caption and every drawing.
removed=[]
for p in list(d.paragraphs):
 if p.style.name.startswith('Heading') and re.match(r'^(Figure 4\.\d+|Listing (?:5|C)\.\d+)\s',p.text):
  removed.append(p.text);remove(p)
 if p.style.name.startswith('Heading') and not p.text.strip() and not p._p.xpath('.//w:sectPr'):remove(p)

# Extend and alphabetize the existing abbreviation table.
abbrev={r.cells[0].text:r.cells[1].text for r in d.tables[0].rows[1:]}
abbrev.update({'ARIMA':'Autoregressive Integrated Moving Average','CORS':'Cross-Origin Resource Sharing','CSV':'Comma-Separated Values','DSSAT':'Decision Support System for Agrotechnology Transfer','FAO':'Food and Agriculture Organization of the United Nations','FR':'Functional Requirement','GIEWS':'Global Information and Early Warning System on Food and Agriculture','GPS':'Global Positioning System','HTTPS':'Hypertext Transfer Protocol Secure','LSTM':'Long Short-Term Memory','SDK':'Software Development Kit','UTC':'Coordinated Universal Time'})
t=d.tables[0];row_template=deepcopy(t.rows[1]._tr)
for row in list(t.rows)[1:]:t._tbl.remove(row._tr)
for term,meaning in sorted(abbrev.items(),key=lambda x:x[0].lower()):
 t._tbl.append(deepcopy(row_template));row=t.rows[-1];row.cells[0].text=term;row.cells[1].text=meaning
 for c in row.cells:
  for p in c.paragraphs:
   p.paragraph_format.space_after=Pt(3)
   for r in p.runs:r.font.name='Times New Roman';r.font.size=Pt(10.5)

# Make evidence tables state findings directly; evidence status remains explicit.
d.tables[6].rows[4].cells[2].text='Component interactions and recorded screenshots'
d.tables[6].rows[5].cells[2].text='Recorded component outcomes and model metrics'
conclusions=['Shared client and service workflow','Reproduced separate-stage synthetic holdout metrics','Explicit weighted decision index with completed scoring checks','Completed date and state checks in controlled components','Profile, requirement and trade interfaces','Completed English and Sinhala component checks']
for row,txt in zip(d.tables[15].rows[1:],conclusions):row.cells[2].text=txt

# Extract screenshot blobs before replacing the old one-image-per-page block.
screens=[]
for n in range(30):
 h=original[706+4*n] if n<24 else None
 # The two section boundaries shift the paragraph indices of administrator screenshots.
 start=next(i for i,p in enumerate(original) if p.text.startswith(f'B.{n+1} ') and p.style.name=='Heading 3')
 end=next((i for i in range(start+1,len(original)) if original[i].style.name in ('Heading 3','Heading 1')),828)
 paras=original[start:end]
 draw=next(p for p in paras if p._p.xpath('.//w:drawing'))
 rid=draw._p.xpath('.//a:blip')[0].get(qn('r:embed'))
 blob=d.part.related_parts[rid].blob
 caption=next(p.text for p in paras if p.style.name=='Caption')
 desc=next(p.text for p in paras if p.style.name=='Normal' and p.text.strip())
 screens.append((blob,caption,desc))

body=d._element.body; a=body.index(original[706]._p);b=body.index(original[828]._p)
for el in list(body)[a:b]:body.remove(el)
# All screenshots now belong to the portrait body section; the final model figures retain landscape A4.
for n in range(0,30,2):
 if n:
  p=d.add_paragraph();p.paragraph_format.page_break_before=True;p.paragraph_format.space_after=Pt(0);p.paragraph_format.space_before=Pt(0);p.paragraph_format.line_spacing=Pt(1)
  body.remove(p._p);original[828]._p.addprevious(p._p)
 t=d.add_table(rows=1 if n<24 else 2,cols=2 if n<24 else 1);t.autofit=False
 width=6.5 if n>=24 else 3.25
 for grid in t._tbl.tblGrid.gridCol_lst:grid.set(qn('w:w'),str(round(width*1440)))
 for j in range(2):
  blob,cap,desc=screens[n+j];c=t.cell(0,j) if n<24 else t.cell(j,0);c.width=Inches(width)
  cp=c._tc.get_or_add_tcPr();mar=OxmlElement('w:tcMar')
  for side in ('top','left','bottom','right'):
   e=OxmlElement('w:'+side);e.set(qn('w:w'),'70');e.set(qn('w:type'),'dxa');mar.append(e)
  cp.append(mar)
  p=c.paragraphs[0];p.alignment=WD_ALIGN_PARAGRAPH.CENTER
  im=Image.open(BytesIO(blob));ratio=im.width/im.height
  w=min(2.85,6.25*ratio) if n<24 else min(6.3,3.1*ratio)
  p.add_run().add_picture(BytesIO(blob),width=Inches(w))
  p.paragraph_format.space_after=Pt(4);p.paragraph_format.keep_with_next=True
  p=c.add_paragraph(cap,style='Caption');p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.keep_with_next=True
  p=c.add_paragraph(desc);p.paragraph_format.space_after=Pt(6)
  for p in c.paragraphs:
   p.paragraph_format.space_before=Pt(0);p.paragraph_format.line_spacing=1.0
   for r in p.runs:
    if r.text:r.font.name='Times New Roman';r.font.size=Pt(9.5);r.font.color.rgb=RGBColor(0,0,0)
 for row in t.rows:row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
 body.remove(t._tbl);original[828]._p.addprevious(t._tbl)

for p in d.paragraphs:
 if p.style.name=='Heading 1':p.paragraph_format.page_break_before=True
 if p.text.startswith('Figure 4.') and p.style.name=='Caption':p.paragraph_format.keep_with_next=False
 if p.style.name.startswith('Heading'):
  for r in p.runs:r.font.color.rgb=RGBColor(0,0,0)
 # Use the revised title wherever it appears as ordinary text.
 if 'to balance supply and demand in agricultural markets' in p.text.lower() and p.style.name not in ('Code','Reference'):
  settext(p,re.sub('to balance supply and demand in agricultural markets','for crop planning and market coordination',p.text,flags=re.I))

for sec in d.sections:
 landscape=sec.page_width>sec.page_height
 sec.page_width=Mm(297 if landscape else 210);sec.page_height=Mm(210 if landscape else 297)
 # Retain existing margins, page-number fields and chapter/body numbering.
main=d.sections[1]._sectPr
for tag in ('w:pgMar','w:pgNumType'):
 old=main.find(qn(tag))
 if old is not None:main.remove(old)
 new=body_section_template.find(qn(tag))
 if new is not None:main.append(deepcopy(new))
num=main.find(qn('w:pgNumType'))
if num is None:num=OxmlElement('w:pgNumType');main.append(num)
num.set(qn('w:fmt'),'decimal');num.set(qn('w:start'),'1')
# Keep front-matter lists compact, with consistent typography and no near-empty spill pages.
front=True;in_list=False
for p in d.paragraphs:
 if p.style.name=='Heading 1' and p.text.startswith('CHAPTER 1'):front=False
 if not front:break
 if p.text.startswith('LIST OF '):in_list=True
 if in_list and not p.text.strip() and not p._p.xpath('.//w:sectPr') and not p._p.xpath('.//w:drawing'):
  remove(p);continue
 if in_list and p.style.name=='Normal' and p.text.strip():
  p.paragraph_format.space_before=Pt(0);p.paragraph_format.space_after=Pt(2);p.paragraph_format.line_spacing=1.0
  for r in p.runs:r.font.size=Pt(10.5)
for name in ('toc 1','toc 2','toc 3'):
 if name in d.styles:
  st=d.styles[name];st.font.size=Pt(10.5);st.paragraph_format.space_before=Pt(0);st.paragraph_format.space_after=Pt(2);st.paragraph_format.line_spacing=1.0
for row in d.tables[0].rows:
 for c in row.cells:
  for p in c.paragraphs:
   p.paragraph_format.space_before=Pt(0);p.paragraph_format.space_after=Pt(1);p.paragraph_format.line_spacing=1.0
# Keep the first source listing with the Appendix C introduction.
remove(original[830])
for style in d.styles:
 if style.name.startswith('Heading') or style.name=='Title':style.font.color.rgb=RGBColor(0,0,0)
d.core_properties.title='Smart Crop Forecasting An IT Framework for Crop Planning and Market Coordination'
d.core_properties.subject='Revised thesis on the AgriLanka crop planning and market coordination prototype'
d.save(out)
assert [p.text for p in d.paragraphs if p.style.name=='Reference']==refs
assert [p.text for p in d.paragraphs if p.style.name=='Code']==code
media_after={hashlib.sha256(rel.target_part.blob).hexdigest() for rel in d.part.rels.values() if 'image' in rel.reltype}
assert media_before==media_after
assert len(d.inline_shapes)==len(Document(src).inline_shapes)
audit={'source':str(src),'output':str(out),'rewritten_paragraphs':len(changes)+len(extra),'removed_duplicate_headings':removed,'original_images':len(Document(src).inline_shapes),'final_images':len(d.inline_shapes),'references_preserved':len(refs),'code_paragraphs_preserved':len(code),'abbreviations':len(abbrev),'screenshots':len(screens),'screenshot_pages':15,'sections':len(d.sections)}
(work/'revision_audit.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
(work/'revised_paragraphs.txt').write_text('\n'.join(f'{i}|{p.style.name}|{p.text}' for i,p in enumerate(d.paragraphs)),encoding='utf-8')
print(json.dumps(audit,indent=2))
