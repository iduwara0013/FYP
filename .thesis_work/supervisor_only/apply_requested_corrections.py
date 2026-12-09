from pathlib import Path
from copy import deepcopy
from collections import Counter
from io import BytesIO
import hashlib,json,re
from docx import Document
from docx.shared import Inches,Pt
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image

root=Path.cwd();work=root/'.thesis_work/supervisor_only'
source=Path(r'C:\Users\ASUS\Downloads\Smart_Crop1_All_A4.docx')
output=root/'docs/Smart_Crop1_Supervisor_Only_Title_Unchanged.docx'
d=Document(source);ps=list(d.paragraphs);title=ps[1].text;title_xml=ps[1]._p.xml
original_text=[p.text for p in ps];changes={};removed=set()
original_tables=[deepcopy(t._tbl) for t in d.tables]
refs=[p.text for p in ps if p.style.name=='Reference'];code=[p.text for p in ps if p.style.name=='Code']
media_before=Counter(hashlib.sha256(r.target_part.blob).hexdigest() for r in d.part.rels.values() if 'image' in r.reltype)
main_section=deepcopy(d.sections[1]._sectPr)
def edit(i,text,reason):
 p=ps[i];assert i!=1 and p.style.name not in ('Code','Reference');assert not p._p.xpath('.//w:drawing')
 if text==p.text:return
 before=p.text;fmt=deepcopy(p.runs[0]._r.rPr) if p.runs and p.runs[0]._r.rPr is not None else None
 p.clear();r=p.add_run(text)
 if fmt is not None:r._r.insert(0,fmt)
 changes[i]={'before':original_text[i],'after':text,'reason':reason}
def delete(i,reason):
 p=ps[i];removed.add(i);changes[i]={'before':original_text[i],'after':'','reason':reason}
 if p._p.getparent() is not None:p._p.getparent().remove(p._p)
def replace(i,old,new,reason):
 assert old in ps[i].text,(i,old)
 edit(i,ps[i].text.replace(old,new),reason)

# Item 9.8: correct sentences whose grammar obscures or changes their technical meaning.
for line in (work/'language_corrections.txt').read_text(encoding='utf-8').splitlines():
 i,text=line.split('|',1);edit(int(i),text,'9.8 sentence meaning and technical language')
for i in (241,333,610,613,625):changes[i]['reason']='5 unsupported claim correction; 9.8 clarity'

# Front matter: retain the title and the original declaration wording except the requested template sentence.
replace(16,'Any material previously submitted for another qualification must be identified before final submission.','No part of this thesis has previously been submitted for another degree or qualification.','9.2 definite declaration; author confirmed no previous submission')
edit(23,"Farmers make decisions about what to produce weeks or months before harvest. Weather forecasts and current wholesale prices help with planning, but provide limited information about registered cultivation intentions and likely demand at harvest. This research developed AgriLanka, a mobile-oriented information-technology framework that connects crop forecasting and market-coordination workflows for Sri Lankan farmers, buyers and administrators. AgriLanka uses an Expo and React Native client, a Spring Boot operational API, Flask prediction services, a FastAPI recommendation service and Cloud Firestore. Two XGBoost pipelines estimate farm production and baseline price from crop and farm context. Deterministic scoring combines yield, price, estimated demand, planned supply, competition, weather suitability, gross revenue and risk. A selected recommendation can be saved as a cultivation plan with preparation tasks, fertilizer review dates, weather-related guidance and reminders through to harvest. Buyer-discovery and trade workflows support contact with potential market participants. Evaluation includes repository inspection, automated component and calendar checks, bilingual translation checks, stored backend unit-test reports and recorded model holdout results. The recorded synthetic holdout achieved R-squared values of 0.9102 for production and 0.9691 for price. These values describe fit within the synthetic dataset; the evaluation records distinguish completed component checks from interrupted suites and unexecuted integration scenarios. The research provides an integrated decision-support prototype linking recommendations with cultivation records. Further work requires observed farm data, aligned geographic and harvest-time definitions for demand and supply, role-based user evaluation and stronger identity and access controls before public deployment.",'9.1 abstract corrections and update after claim revisions')
replace(27,'public institutions that provided the agricultural information that was used, and software libraries that were used to create the prototype.','the public institutions whose publications informed the agricultural background, and the developers of the software libraries used to create the prototype.','9.3 clarify institutional contribution')
edit(28,'Resources from the Department of Agriculture, the Department of Census and Statistics, HARTI and FAO informed the local and international context of agricultural information systems. HARTI bulletins provide market information for the application. The baseline production and price models were trained on a synthetic dataset; these institutional resources are acknowledged as contextual information rather than an observed farm-level training dataset. Their use does not imply institutional endorsement of this implementation.','9.3 distinguish contextual resources from synthetic training data')

# Item 8.6: move repeated qualifications to Section 7.4 while retaining methods and results.
replace(269,'A technically competent application may fall apart if it requires too much input, presents uncertainty or is cumbersome in usage.','A technically capable application may be difficult to use if it requires excessive input, presents uncertainty unclearly or has cumbersome navigation.','9.8 clarify sentence meaning')
replace(276,'Project records include comparisons of','Project records describe consideration of','5 avoid implying an unreported comparative benchmark')
replace(398,'The systems of Cultivation management and Trade Hub have advanced in a way that has gone beyond the limits of this diagram.','Cultivation management and Trade Hub were extended after this diagram was created.','9.8 clarify sentence meaning')
replace(487,', but it does not guarantee a sale or profit.','.','8.6 move sale and profit limitation to 7.4')
replace(470,'However, this daily price signal is not a validated forecast for the price at harvest. ','','8.6 move price-horizon limitation to 7.4')
replace(512,'This is a decision index on the configured scale, not a calibrated percentage probability of success.','This is a decision index on the configured scale.','8.6 move confidence interpretation to 7.4')
edit(517,'At present, data aggregation covers a full season and calendar year.','8.6 consolidate aggregation limitations in 7.4')
replace(520,' Having finished some activity or scored some progress does not mean that the field activity was performed properly.','','8.6 move task-progress limitation to 7.4')
replace(527,' Even a mathematically correct demand gap can mislead if demand and planned supply represent different populations.','','8.6 move construct limitation to 7.4')
replace(538,'These choices aim to improve consistency, but representative users still need to assess usability and readability.','These choices aim to improve consistency.','8.6 move usability limitation to 7.4')
edit(575,'Appendix F presents additional machine learning evaluation figures for the production and price models discussed in Section 6.2.4. The diagnostics reproduce the recorded seeded synthetic holdout.','8.6 move evaluation limitations to 7.4')
replace(611,"These features link data to documented activity, but they don't demonstrate that farmers select better crops, get better prices, or cut down on regional surplus.",'These features link information to recorded activities.','8.6 move market-impact limitation to 7.4')

# Section 7.4 collects the existing qualifications by topic; it adds no field results or test passes.
edit(616,'The baseline production and price models were trained and evaluated using synthetic records. Their holdout results measure fit within the synthetic distribution rather than observed-farm accuracy, future-year performance or resilience to unfamiliar regions, varieties and market shocks. The dataset requires an explicit generator, documented assumptions and versioned source statistics for complete reproduction. Price evaluation uses known dataset production instead of first-stage predictions, so its reported error excludes propagated production error. Crop medians were calculated before splitting, allowing test production to influence a reference statistic. The optional HARTI price blend has a different source and horizon and is outside the baseline metrics. Its promotion rule compares stored MAEs that may come from different periods. Comparable benchmark results for alternative algorithms and end-to-end revenue accuracy have not been established. Relative-supply importance describes the saved model rather than a causal agricultural effect.','8.6 consolidate model and evaluation limitations')
edit(617,'Demand is a production-based proxy rather than measured buyer demand. Planned supply covers matching active plans from participating users, with seasonal rather than harvest-week aggregation. It excludes non-participants and does not distinguish grades, destinations or sale commitments. Geographic, temporal, population and unit differences limit interpretation of the computed demand gap. The effect of creating, amending, cancelling and harvesting a plan on live supply totals and subsequent recommendations remains to be demonstrated. The score is a configured decision index rather than a calibrated probability. Market balance, reduced volatility, higher farmer income and guaranteed sales have not been measured.','8.6 consolidate demand and supply limitations; 5 planned-supply evidence boundary')
limits=[
('Software verification','The earlier full Python suite and targeted Maven run were interrupted. Completed component checks and stored backend unit-test reports support only their specified cases. Full authenticated role workflows, the live prediction chain and buyer-trade integration have no completed end-to-end results. E21 was not run, so native push receipt and navigation to a particular activity remain unverified. A push ticket does not establish that a farmer received, read or acted on a reminder. Browser execution and screenshots cannot establish native-device behaviour. Load, penetration, uptime, latency and reproducible hardware-benchmark results are also unavailable.'),
('Agronomic and financial interpretation','Weather thresholds are software rules rather than a calibrated crop-water model, and an external forecast may differ from plot conditions. Irrigation volume is not calculated from soil water storage or evapotranspiration. Fertilizer checkpoints and quantities require local advice based on soil and variety; the numerical fertilizer default is a model input rather than a prescription. Task completion records user entries rather than verified field execution or biological crop growth. Gross revenue excludes production and transaction costs, quality losses and unsold quantities. Wholesale prices are not guaranteed farmgate or harvest prices.'),
('Deployment and user evaluation','Public deployment requires verified server-side identity, role and ownership enforcement, appropriate CORS and HTTPS settings, hardened Firestore rules, rate limits and secret management. A supplied farmer identifier alone is insufficient authorization. A successful frontend build establishes compilation and packaging rather than live service or database access. HARTI ingestion depends on public availability and bulletin layouts; optional providers add further availability dependencies. Complete multi-device offline conflict resolution remains unfinished. Translation and interface checks do not establish representative usability, comprehension or adoption. No controlled field study or statistical test of the proposed market-coordination hypothesis is reported. Payment settlement, invoicing and dispute resolution are outside the evaluated workflow.'),
('Interpretation of the design and comparison','The original diagrams include earlier SQL, ARIMA, Google Maps and confidence-loop concepts. Their labels are conceptual and do not establish deployed storage, automated retuning or calibrated confidence. The existing-system comparison concerns documented functions, not comparative predictive accuracy or market outcomes. Documentation of a commercial service does not establish its current availability, cost or Sri Lankan deployment. Synthetic assumptions and pre-split reference statistics affect internal validity; demand proxies, timing differences and progress measures affect construct validity; and the absence of observed multi-season farm records and representative users affects external validity.')]
for label,body in limits:
 p=ps[618].insert_paragraph_before(style='Normal');r=p.add_run(label+'. ');r.bold=True;p.add_run(body)

# Item 9.7: add only the requested pointers; preserve the surrounding passages.
edit(463,ps[463].text+' Figures B.3–B.12 show the main farmer interfaces; Figures B.21–B.30 show buyer and administration screens.','9.7 cite key screenshots in Chapter 5; 9.8 clarity')
edit(568,ps[568].text+' Figures B.9–B.12 illustrate the cultivation and prediction screens, and Figures B.16–B.17 show settings and language options.','9.7 cite key screenshots in Chapter 6; 9.8 clarity')

# Item 9.4: retain the actual captions and drawings, removing only their heading duplicates.
for i,p in enumerate(ps):
 if p.style.name.startswith('Heading') and re.match(r'^(Figure 4\.\d+|Listing (?:5|C)\.\d+)\s',p.text):delete(i,'9.4 remove duplicate caption heading')

# Item 9.6: add missing terms, preserving every existing abbreviation and its meaning.
# Keep the traceability-table caption and header with its first data row after pagination changes.
for cell in d.tables[12].rows[0].cells:
 for p in cell.paragraphs:p.paragraph_format.keep_with_next=True
t=d.tables[0];existing={r.cells[0].text for r in t.rows[1:]};template=deepcopy(t.rows[-1]._tr)
additions={'ARIMA':'Autoregressive Integrated Moving Average','CORS':'Cross-Origin Resource Sharing','CSV':'Comma-Separated Values','DSSAT':'Decision Support System for Agrotechnology Transfer','FAO':'Food and Agriculture Organization of the United Nations','FR':'Functional Requirement','GIEWS':'Global Information and Early Warning System on Food and Agriculture','GPS':'Global Positioning System','HTTPS':'Hypertext Transfer Protocol Secure','LSTM':'Long Short-Term Memory','SDK':'Software Development Kit','UTC':'Coordinated Universal Time'}
for term,meaning in additions.items():
 if term not in existing:
  t._tbl.append(deepcopy(template));r=t.rows[-1];r.cells[0].text=term;r.cells[1].text=meaning
  for c in r.cells:
   for p in c.paragraphs:
    p.paragraph_format.space_after=Pt(2);p.paragraph_format.line_spacing=1
    for run in p.runs:run.font.name='Times New Roman';run.font.size=Pt(10.5)

# Appendix B: preserve screenshot pixels, numbering and descriptions; change only page arrangement.
c_anchor=next(p for p in ps if p.style.name=='Heading 1' and p.text.startswith('APPENDIX C'))
b_first=next(p for p in ps if p.style.name=='Heading 3' and p.text.startswith('B.1 '))
screens=[]
for n in range(1,31):
 start=next(i for i,p in enumerate(ps) if p.style.name=='Heading 3' and p.text.startswith(f'B.{n} '))
 end=next(i for i in range(start+1,len(ps)) if ps[i].style.name in ('Heading 3','Heading 1'))
 group=ps[start:end];draw=next(p for p in group if p._p.xpath('.//w:drawing'))
 rid=draw._p.xpath('.//a:blip')[0].get(qn('r:embed'));blob=d.part.related_parts[rid].blob
 caption=next(p.text for p in group if p.style.name=='Caption')
 desc=next(p.text for p in group if p.style.name=='Normal' and p.text.strip())
 screens.append((blob,caption,desc))
body=d._element.body;a=body.index(b_first._p);b=body.index(c_anchor._p)
for el in list(body)[a:b]:body.remove(el)
for n in range(0,30,2):
 if n:
  p=d.add_paragraph();p.paragraph_format.page_break_before=True;p.paragraph_format.space_after=Pt(0);p.paragraph_format.space_before=Pt(0);p.paragraph_format.line_spacing=Pt(1)
  body.remove(p._p);c_anchor._p.addprevious(p._p)
 table=d.add_table(rows=1 if n<24 else 2,cols=2 if n<24 else 1);table.autofit=False
 width=3.25 if n<24 else 6.5
 for g in table._tbl.tblGrid.gridCol_lst:g.set(qn('w:w'),str(round(width*1440)))
 for j in range(2):
  blob,cap,desc=screens[n+j];cell=table.cell(0,j) if n<24 else table.cell(j,0);cell.width=Inches(width)
  margins=OxmlElement('w:tcMar')
  for side in ('top','left','bottom','right'):
   x=OxmlElement('w:'+side);x.set(qn('w:w'),'70');x.set(qn('w:type'),'dxa');margins.append(x)
  cell._tc.get_or_add_tcPr().append(margins)
  p=cell.paragraphs[0];p.alignment=1;im=Image.open(BytesIO(blob));ratio=im.width/im.height
  imgwidth=min(2.85,6.25*ratio) if n<24 else min(6.3,3.1*ratio)
  p.add_run().add_picture(BytesIO(blob),width=Inches(imgwidth));p.paragraph_format.keep_with_next=True
  p=cell.add_paragraph(cap,style='Caption');p.alignment=1;p.paragraph_format.keep_with_next=True
  cell.add_paragraph(desc)
  for p in cell.paragraphs:
   p.paragraph_format.space_before=Pt(0);p.paragraph_format.space_after=Pt(4);p.paragraph_format.line_spacing=1
   for run in p.runs:
    if run.text:run.font.name='Times New Roman';run.font.size=Pt(9.5)
 for row in table.rows:row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
 body.remove(table._tbl);c_anchor._p.addprevious(table._tbl)

# Item 9.5: chapter breaks make pagination unambiguous; Word regenerates the contents after rendering.
for p in d.paragraphs:
 if p.style.name=='Heading 1':p.paragraph_format.page_break_before=True
 if p.text.startswith('Source: apps/Backend/python_backend/src/services/harti_price_forecast.py, lines 81-98.'):
  p.paragraph_format.page_break_before=True;p.paragraph_format.keep_with_next=True
for name in ('toc 1','toc 2'):
 if name in d.styles:
  fmt=d.styles[name].paragraph_format;fmt.space_before=Pt(0);fmt.space_after=Pt(5);fmt.line_spacing=1.1
# Removing the old screenshot landscape section must not change body margins or page-number restart.
main=d.sections[1]._sectPr
for tag in ('w:pgMar','w:pgNumType'):
 old=main.find(qn(tag))
 if old is not None:main.remove(old)
 new=main_section.find(qn(tag))
 if new is not None:main.append(deepcopy(new))
num=main.find(qn('w:pgNumType'))
if num is None:num=OxmlElement('w:pgNumType');main.append(num)
num.set(qn('w:fmt'),'decimal');num.set(qn('w:start'),'1')

# Assertions protect content outside the explicit correction list.
assert ps[1].text==title and ps[1]._p.xml==title_xml
assert [p.text for p in d.paragraphs if p.style.name=='Reference']==refs
assert [p.text for p in d.paragraphs if p.style.name=='Code']==code
for i,p in enumerate(ps):
 if i not in changes and p._p.getparent() is not None:assert p.text==original_text[i],i
original_table_texts=[[c.text for row in t.rows for c in row.cells] for t in Document(source).tables[1:]]
current_table_texts=[[c.text for row in t.rows for c in row.cells] for t in d.tables[1:]]
for content in original_table_texts:assert content in current_table_texts,'Original table content changed'
media_after=Counter(hashlib.sha256(r.target_part.blob).hexdigest() for r in d.part.rels.values() if 'image' in r.reltype)
assert media_before==media_after
assert len(d.inline_shapes)==len(Document(source).inline_shapes)
d.save(output)
audit={'source':str(source),'output':str(output),'title_unchanged':title,'changed_paragraphs':len(changes),'changes':changes,'references_preserved':len(refs),'code_paragraphs_preserved':len(code),'images_preserved':len(d.inline_shapes),'existing_tables_preserved':len(original_tables)-1,'screenshots':30,'signature_left_for_author':True}
(work/'change_audit.json').write_text(json.dumps(audit,indent=2,ensure_ascii=False),encoding='utf-8')
(work/'corrected_paragraphs.txt').write_text('\n'.join(f'{i}|{p.style.name}|{p.text}' for i,p in enumerate(d.paragraphs)),encoding='utf-8')
print(json.dumps({k:v for k,v in audit.items() if k!='changes'},indent=2))
