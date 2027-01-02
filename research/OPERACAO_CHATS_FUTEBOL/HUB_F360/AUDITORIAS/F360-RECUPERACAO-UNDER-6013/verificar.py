from pathlib import Path
import openpyxl,subprocess,json,fitz
from PIL import Image,ImageOps,ImageDraw
P=Path(__file__).parent;H=P.parent/'f360_historica_20261218/helpers';checks=[]
for f in P.glob('*.xlsx'):
 w=openpyxl.load_workbook(f);args=[]
 for i,s in enumerate(w):args += ['--print-output' if i==0 else '--print-input',s.title]
 subprocess.run(['python',str(H/'set_default_font.py'),str(f),'--middle']+args,check=True,capture_output=True)
 subprocess.run(['python',str(H/'set_default_font.py'),str(f),'--middle']+args,check=True,capture_output=True)
 r=subprocess.run(['python',str(H/'check_style.py'),str(f),'--middle']+args,capture_output=True,text=True);checks.append({'file':f.name,'style_exit':r.returncode,'style':r.stdout+r.stderr})
 q=subprocess.run(['python',str(H/'check_formulas.py'),str(f)],capture_output=True,text=True);checks[-1].update(formula_exit=q.returncode,formula=q.stdout+q.stderr)
 assert r.returncode==0 and q.returncode==0,(f,r.stdout,r.stderr,q.stdout)
 for s in w:
  assert s.max_row>=7
  for row in s:
   for c in row:assert c.data_type!='e',(f,s.title,c.coordinate,c.value)
checks.append({'assertions':'3XLSX loadable; no error cells; styled and formula-checked'})
imgs=[]
for f in P.glob('*.pdf'):
 d=fitz.open(f);print(f.name,len(d),'pages');assert len(d)>0
 for i,page in enumerate(d):
  text=page.get_text();assert len(text)>60
  pic=page.get_pixmap(matrix=fitz.Matrix(.65,.65));im=Image.frombytes('RGB',[pic.width,pic.height],pic.samples);im=ImageOps.expand(im,border=(4,22,4,4),fill='white');ImageDraw.Draw(im).text((5,4),f'{f.stem} p{i+1}',fill='black');imgs.append(im)
for f in P.glob('*.png'):
 if f.name.startswith(('AUDITORIA_','COMPARATIVO_')):
  im=Image.open(f).convert('RGB');im.thumbnail((550,420));im=ImageOps.expand(im,border=(4,22,4,4),fill='white');ImageDraw.Draw(im).text((5,4),f.stem[:65],fill='black');imgs.append(im)
width=1100;h=sum(max(i.height for i in imgs[j:j+2]) for j in range(0,len(imgs),2));out=Image.new('RGB',(width,h),'#cdd3da');y=0
for j in range(0,len(imgs),2):
 for k,im in enumerate(imgs[j:j+2]):out.paste(im,(k*550,y))
 y+=max(i.height for i in imgs[j:j+2])
out.save(P/'REVISAO_VISUAL.jpg');(P/'VERIFICACAO_LOCAL.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2));print('Verification passed',len(imgs),'views')
