"""Render reproducible statistical figures with ReportLab and PDFium."""
from pathlib import Path
import json, math
import numpy as np
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, Color
import pypdfium2 as pdfium

root=Path(r'D:\Final year\FYP\.thesis_work\appendices')
data=json.loads((root/'diagnostics.json').read_text(encoding='utf-8'))
W,H=1000,680
green=HexColor('#24634f'); blue=HexColor('#346c8d'); ink=HexColor('#192d29'); grey=HexColor('#d9dfdc')
labels={'land_area_ha':'Land area (ha)','rainfall_mm':'Rainfall (mm)','production_kg':'Production (kg)','price_rs_per_kg':'Price (Rs/kg)','fertilizer_kg':'Fertilizer (kg)','farmer_experience_yrs':'Experience (years)','year':'Year','yield_t_ha':'Yield (t/ha)','yield_kg_per_ha':'Yield (kg/ha)','crop':'Crop','season':'Season','region':'Region','district':'District','irrigation':'Irrigation','relative_supply':'Relative supply'}
def label(x):return labels.get(x,x.replace('_',' ').capitalize())
def text(c,x,y,s,size=11,bold=False,align='left',color=ink):
 c.setFillColor(color);c.setFont('Helvetica-Bold' if bold else 'Helvetica',size)
 getattr(c,{'left':'drawString','right':'drawRightString','center':'drawCentredString'}[align])(x,y,str(s))
def start(name,title,subtitle):
 path=root/(name+'.pdf');c=canvas.Canvas(str(path),pagesize=(W,H))
 text(c,30,H-35,title,19,True);text(c,30,H-57,subtitle,10)
 return c,path
def finish(c,path):
 text(c,30,16,'AgriLanka | Synthetic development data | Diagnostics generated 29 October 2026',9)
 c.save();pdf=pdfium.PdfDocument(str(path));pdf[0].render(scale=2).to_pil().save(path.with_suffix('.png'))
def fmt(v):
 if abs(v)>=1000:return f'{v:,.0f}'
 if abs(v)>=10:return f'{v:.0f}'
 return f'{v:.1f}'
def axes(c,box,xmin,xmax,ymin,ymax,xlabel,ylabel,title):
 x,y,w,h=box
 text(c,x+w/2,y+h+20,title,12,True,'center')
 c.setStrokeColor(grey);c.setLineWidth(.5)
 for j in range(5):
  yy=y+h*j/4;c.line(x,yy,x+w,yy);text(c,x-8,yy-3,fmt(ymin+(ymax-ymin)*j/4),9,align='right')
  xx=x+w*j/4;text(c,xx,y-17,fmt(xmin+(xmax-xmin)*j/4),9,align='center')
 c.setStrokeColor(ink);c.line(x,y,x+w,y);c.line(x,y,x,y+h)
 text(c,x+w/2,y-36,xlabel,10,align='center')
 c.saveState();c.translate(x-53,y+h/2);c.rotate(90);text(c,0,0,ylabel,10,align='center');c.restoreState()
 def pos(a,b):return x+w*(a-xmin)/(xmax-xmin), y+h*(b-ymin)/(ymax-ymin)
 return pos
def hist(c,box,counts,edges,xlabel,title,color=green):
 counts=np.asarray(counts);edges=np.asarray(edges);top=max(counts)*1.12
 pos=axes(c,box,float(edges[0]),float(edges[-1]),0,top,xlabel,'Records',title)
 for n,a,b in zip(counts,edges[:-1],edges[1:]):
  xx,yy=pos(a,0);xx2,yy2=pos(b,n);c.setFillColor(color);c.rect(xx+.5,yy,max(1,xx2-xx-1),yy2-yy,fill=1,stroke=0)
def bars(c,box,names,values,title,xlabel,color=green,counts=None):
 x,y,w,h=box;top=max(values)*1.16
 text(c,x+w/2,y+h+22,title,13,True,'center')
 step=h/len(names)
 for j in range(5):
  xx=x+w*j/4;c.setStrokeColor(grey);c.line(xx,y,xx,y+h);text(c,xx,y-18,fmt(top*j/4),9,align='center')
 for i,(name,v) in enumerate(zip(names,values)):
  yy=y+h-step*(i+.8);text(c,x-8,yy+step*.12,name,10,align='right')
  c.setFillColor(color);c.rect(x,yy,w*v/top,step*.65,fill=1,stroke=0)
  suffix=f' (n={counts[i]})' if counts is not None else ''
  text(c,x+w*v/top+4,yy+step*.12,fmt(v)+suffix,8)
 text(c,x+w/2,y-38,xlabel,10,align='center')

c,p=start('figure_F1','Synthetic dataset distributions','Full dataset: 20,000 records. Bin heights are record counts; these are not observed farm measurements.')
for col,box in zip(['land_area_ha','rainfall_mm','production_kg','price_rs_per_kg'],[(85,385,370,180),(585,385,370,180),(85,100,370,180),(585,100,370,180)]):
 d=data['histograms'][col];hist(c,box,d['counts'],d['edges'],label(col),label(col))
finish(c,p)

c,p=start('figure_F2','Crop and district coverage','Full synthetic dataset. Counts show dataset composition, not participation or regional production totals.')
for col,box in [('crop',(150,75,290,490)),('district',(660,75,260,490))]:
 d=data['coverage'][col];items=sorted(d.items(),key=lambda v:v[1],reverse=True)
 bars(c,box,[x[0] for x in items],[x[1] for x in items],col.capitalize()+' coverage','Synthetic records')
finish(c,p)

c,p=start('figure_F3','Pearson correlation of numeric dataset variables','Full synthetic dataset. Association is descriptive; it does not establish causation or field validity.')
cols=data['numeric_columns']; corr=data['correlation'];n=len(cols);cell=min(52,450/n);x0=330;y0=110
for i in range(n):
 text(c,x0-10,y0+(n-i-.65)*cell,label(cols[i]),10,align='right')
 c.saveState();c.translate(x0+(i+.4)*cell,y0-10);c.rotate(48);text(c,0,0,label(cols[i]),9,align='right');c.restoreState()
 for j in range(n):
  v=corr[i][j];t=abs(v);base=(.16,.4,.32) if v>=0 else (.65,.24,.18)
  color=Color(*[1-(1-b)*t for b in base]);c.setFillColor(color);xx=x0+j*cell;yy=y0+(n-i-1)*cell
  c.rect(xx,yy,cell,cell,fill=1,stroke=0);text(c,xx+cell/2,yy+cell*.4,f'{v:.2f}',9,align='center',color=HexColor('#ffffff') if t>.6 else ink)
text(c,830,460,'Colour scale',11,True)
for j in range(101):
 v=-1+2*j/100;t=abs(v);base=(.16,.4,.32) if v>=0 else (.65,.24,.18)
 c.setFillColor(Color(*[1-(1-b)*t for b in base]));c.rect(850,160+j*2.6,20,3,fill=1,stroke=0)
for y,s in [(160,'-1.0'),(290,'0.0'),(420,'+1.0')]:text(c,880,y,s,10)
finish(c,p)

c,p=start('figure_F4','Grouped XGBoost feature importance','Saved models. One-hot category importances are summed to their original input; each model totals 100%.')
for key,box,color in [('production',(170,110,270,440),green),('price',(675,110,250,440),blue)]:
 d=data['models'][key]['importance'];items=sorted(d.items(),key=lambda t:t[1],reverse=True)
 bars(c,box,[label(k) for k,v in items],[100*v for k,v in items],key.capitalize()+' model','Relative importance (%)',color)
finish(c,p)

c,p=start('figure_F5','Actual versus predicted values','Seeded 80/20 synthetic split: 4,000 test records per stage. Price receives known dataset production.')
for key,box,color,unit in [('production',(90,170,360,350),green,'kg'),('price',(585,170,360,350),blue,'Rs/kg')]:
 d=data['models'][key];a=np.asarray(d['actual']);b=np.asarray(d['predicted']);lo=min(a.min(),b.min());hi=max(a.max(),b.max());pad=(hi-lo)*.04;lo-=pad;hi+=pad
 pos=axes(c,box,lo,hi,lo,hi,'Actual ('+unit+')','Predicted ('+unit+')',key.capitalize())
 c.setFillColor(color);c.setFillAlpha(.23)
 for av,bv in zip(a,b):xx,yy=pos(float(av),float(bv));c.circle(xx,yy,1.4,fill=1,stroke=0)
 c.setFillAlpha(1);c.setStrokeColor(HexColor('#a64830'));c.setDash(4,3);c.line(*pos(lo,lo),*pos(hi,hi));c.setDash()
 text(c,box[0],105,f"R2 = {d['r2']:.4f}   MAE = {d['mae']:,.2f} {unit}   RMSE = {d['rmse']:,.2f} {unit}",10)
text(c,40,60,'Dashed line: perfect agreement. These are separate-stage diagnostics, not end-to-end or future-period validation.',11)
finish(c,p)

c,p=start('figure_F6','Residual diagnostics','Residual = actual minus predicted. Test records and stage-two inputs are the same as Figure F.5.')
for key,xb,color,unit in [('production',90,green,'kg'),('price',585,blue,'Rs/kg')]:
 d=data['models'][key];pred=np.asarray(d['predicted']);res=np.asarray(d['actual'])-pred
 lim=max(abs(res.min()),abs(res.max()))*1.08;lo=float(pred.min());hi=float(pred.max());pad=(hi-lo)*.04
 pos=axes(c,(xb,405,355,155),lo-pad,hi+pad,-lim,lim,'Predicted ('+unit+')','Residual ('+unit+')',key.capitalize()+' residuals')
 c.setFillColor(color);c.setFillAlpha(.2)
 for av,bv in zip(pred,res):c.circle(*pos(float(av),float(bv)),1.1,fill=1,stroke=0)
 c.setFillAlpha(1);c.setStrokeColor(HexColor('#a64830'));c.setDash(4,3);c.line(*pos(lo-pad,0),*pos(hi+pad,0));c.setDash()
 counts,edges=np.histogram(res,bins=30);hist(c,(xb,110,355,170),counts,edges,'Residual ('+unit+')',key.capitalize()+' residual distribution',color)
finish(c,p)

c,p=start('figure_F7','Mean absolute error by crop','Same 4,000-row synthetic test split. Sample counts beside each bar help interpret uneven coverage.')
for key,box,color,unit in [('production',(135,75,285,490),green,'kg'),('price',(640,75,265,490),blue,'Rs/kg')]:
 d=sorted(data['models'][key]['per_crop'],key=lambda x:x['mae'],reverse=True)
 bars(c,box,[x['crop'] for x in d],[x['mae'] for x in d],key.capitalize()+' model','MAE ('+unit+')',color,[x['n'] for x in d])
finish(c,p)
print('Rendered seven diagnostic figures:',root)
