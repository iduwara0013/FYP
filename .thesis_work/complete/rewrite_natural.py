from pathlib import Path
from copy import deepcopy
from collections import Counter
from zipfile import ZipFile
import re, json, hashlib
from docx import Document

ROOT=Path(r'D:\Final year\FYP')
WORK=ROOT/'.thesis_work/complete'
SOURCE=ROOT/'docs/Smart_Crop_Forecasting_Complete_Thesis.docx'
OUTPUT=ROOT/'docs/Smart_Crop_Forecasting_Thesis_Natural_Language.docx'
doc=Document(SOURCE)
blocks=re.split(r'^@@(\d+)\s*\n',(WORK/'natural_rewrites.txt').read_text(encoding='utf-8'),flags=re.M)
changes={int(blocks[i]):blocks[i+1].strip() for i in range(1,len(blocks),2)}
audit=[]
for i,new in changes.items():
    par=doc.paragraphs[i]; old=par.text
    assert par.style.name=='Normal',(i,par.style.name)
    assert not par._p.xpath('.//w:drawing|.//w:fldChar|.//w:instrText'),i
    old_cites=re.findall(r'\[\d+\]',old);new_cites=re.findall(r'\[\d+\]',new)
    assert old_cites==new_cites,('Citations changed',i,old_cites,new_cites)
    # Explicit numeric quantities, dates and model settings must remain exact.
    pattern=r'\d+(?:[.,/]\d+)*(?:%)?'
    assert Counter(re.findall(pattern,old))==Counter(re.findall(pattern,new)),('Numbers changed',i,re.findall(pattern,old),re.findall(pattern,new))
    props=deepcopy(par.runs[0]._r.rPr) if par.runs and par.runs[0]._r.rPr is not None else None
    # Keep paragraph formatting and bookmark anchors; replace text runs only.
    for child in list(par._p):
        if child.tag.endswith('}r') or child.tag.endswith('}hyperlink'):par._p.remove(child)
    run=par.add_run(new)
    if props is not None:run._r.insert(0,props)
    audit.append({'paragraph':i,'before':old,'after':new,'citations':old_cites})

# This term describes the same methodological limit and is retained explicitly.
par=doc.paragraphs[564]
par.text=par.text.replace('Reproducibility requires source revisions','Reliability depends on retaining source revisions').replace('and test logs to be retained.','and test logs.')
doc.save(OUTPUT)
check=Document(OUTPUT);original=Document(SOURCE)
assert len(check.paragraphs)==len(original.paragraphs)
assert [p.text for p in check.paragraphs if p.style.name=='Code']==[p.text for p in original.paragraphs if p.style.name=='Code']
assert [p.text for p in check.paragraphs if p.style.name=='Reference']==[p.text for p in original.paragraphs if p.style.name=='Reference']
assert [p.text for p in check.paragraphs if p.style.name.startswith('Heading')]==[p.text for p in original.paragraphs if p.style.name.startswith('Heading')]
assert [[c.text for r in t.rows for c in r.cells] for t in check.tables]==[[c.text for r in t.rows for c in r.cells] for t in original.tables]
def media(path):
    with ZipFile(path) as z:return {n:hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if n.startswith('word/media/') and not n.endswith('/')}
assert media(SOURCE)==media(OUTPUT)
for i,p in enumerate(check.paragraphs):
    if i not in changes:assert p.text==original.paragraphs[i].text,('Unintended text change',i)
assert len(check.inline_shapes)==len(original.inline_shapes)
(WORK/'natural_rewrite_audit.json').write_text(json.dumps({'changed_paragraphs':len(changes),'changes':audit},ensure_ascii=False,indent=2),encoding='utf-8')
print('Rewritten paragraphs:',len(changes))
print('Code, references, headings, tables, screenshot boxes and image hashes unchanged.')
print(OUTPUT)
