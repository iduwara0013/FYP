from pathlib import Path
import json, re, sys
import pypdfium2 as pdfium
from pypdf import PdfReader
from PIL import Image,ImageDraw
root=Path(r'D:\Final year\FYP')
out=root/(sys.argv[2] if len(sys.argv)>2 else '.thesis_work/complete/render')
out.mkdir(parents=True,exist_ok=True)
path=root/(sys.argv[1] if len(sys.argv)>1 else 'docs/Smart_Crop_Forecasting_Complete_Thesis.pdf')
pdf=pdfium.PdfDocument(path);r=PdfReader(path)
records=[]
for i,page in enumerate(pdf):
    im=page.render(scale=1.65).to_pil().convert('RGB');im.save(out/f'page-{i+1:03}.png')
    text=r.pages[i].extract_text() or ''
    records.append({'page':i+1,'words':len(text.split()),'start':text[:150],'end':text[-130:]})
for start in range(0,len(pdf),6):
    board=Image.new('RGB',(1800,1740),'#c5c5c5');draw=ImageDraw.Draw(board)
    for j in range(6):
        n=start+j
        if n>=len(pdf):break
        im=Image.open(out/f'page-{n+1:03}.png');im.thumbnail((580,820))
        x=(j%3)*600+(600-im.width)//2;y=(j//3)*870+30
        board.paste(im,(x,y));draw.text((x,y-22),f'PAGE {n+1}',fill='black')
    board.save(out/f'contact-{start//6+1:02}.jpg',quality=90)
(out/'pages.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
print('Pages:',len(pdf),'Contacts:',(len(pdf)+5)//6)
print('Nearly empty:',[(x['page'],x['words']) for x in records if x['words']<8])
print('Chapter starts:',[(x['page'],x['start'][:85]) for x in records if re.search(r'CHAPTER [1-8]',x['start'])])
