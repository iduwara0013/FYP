from docx import Document
from pypdf import PdfReader
from pathlib import Path
from collections import Counter
import re,json
root=Path.cwd();w=root/'.thesis_work/supervisor'
d=Document(root/'docs/Smart_Crop1_Supervisor_Revised.docx');src=Document(root/'docs/Smart_Crop1_All_A4.docx')
r=PdfReader(w/'revised_preview.pdf');pages=[p.extract_text() or '' for p in r.pages]
text='\n'.join(pages)
checks={}
checks['references_unchanged']=[p.text for p in d.paragraphs if p.style.name=='Reference']==[p.text for p in src.paragraphs if p.style.name=='Reference']
checks['code_unchanged']=[p.text for p in d.paragraphs if p.style.name=='Code']==[p.text for p in src.paragraphs if p.style.name=='Code']
checks['image_count_preserved']=len(d.inline_shapes)==len(src.inline_shapes)==43
checks['all_pages_A4']=all((round(float(p.mediabox.width)),round(float(p.mediabox.height))) in ((595,842),(842,595)) for p in r.pages)
checks['unsupported_phrases_removed']=not any(x.lower() in text.lower() for x in ['proven components','primary analytical point','software is behaving as intended','uses planned supply as an operational signal','unit unit tests','farmers\' buyers','not than two percent','the market.l','based on the art of hypothesis','more immersive aspects','paradigm of the classes'])
start=next(i for i,t in enumerate(pages) if 'APPENDIX B APPLICATION SCREENSHOTS' in t[:100])
end=next(i for i,t in enumerate(pages) if 'APPENDIX C SELECTED SOURCE CODE' in t[:100])
screens=[(i+1,re.findall(r'Figure B\.\d+',pages[i])) for i in range(start,end)]
checks['two_screenshots_per_page']=len(screens)==15 and all(len(x[1])==2 for x in screens)
chapters=[(i+1,t.splitlines()[0],re.search(r'CHAPTER \d [^\n]+',t).group()) for i,t in enumerate(pages) if re.search(r'CHAPTER \d ',t[:100])]
checks['chapter_1_starts_at_1']=chapters[0][1]=='1'
checks['no_duplicate_caption_headings']=not any(p.style.name.startswith('Heading') and re.match(r'^(Figure 4\.|Listing (5|C)\.)',p.text) for p in d.paragraphs)
report={'checks':checks,'physical_pages':len(pages),'chapters':chapters,'screenshot_pages':screens,'near_empty':[(i+1,len(t.split())) for i,t in enumerate(pages) if len(t.split())<8]}
(w/'final_checks.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
(w/'final_text.txt').write_text('\n'.join(f'PAGE {i+1}\n{t}' for i,t in enumerate(pages)),encoding='utf-8')
print(json.dumps(report,indent=2));assert all(checks.values())
