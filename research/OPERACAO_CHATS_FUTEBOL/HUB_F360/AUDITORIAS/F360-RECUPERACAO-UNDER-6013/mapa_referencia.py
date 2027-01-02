from pathlib import Path
import csv,fitz
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
P=Path(__file__).parent;rr=list(csv.DictReader((P.parent/'f360_over_under_6013/RANKINGS_COMPLETOS.csv').open(encoding='utf-8-sig')));rows=[r for r in rr if r['coorte']=='RETROSPECTIVO_TOTAL' and r['dimensao']=='LIGA_MERCADO_PERIODO' and r['lado']=='Over'];keys=list(rows[0]);f=(P/'MAPA_OVER_REFERENCIA_CONGELADA.csv').open('w',newline='',encoding='utf-8-sig');w=csv.DictWriter(f,keys);w.writeheader();w.writerows(rows);f.close();leagues=sorted({r['liga'] for r in rows});cols=[(m,p) for m in ['Gols','Finalizações','Chutes no gol','Escanteios'] for p in ['FT','1T','2T']];by={(r['liga'],r['mercado'],r['periodo']):r for r in rows};vals=np.full((len(leagues),12),np.nan)
for i,l in enumerate(leagues):
 for j,(m,p) in enumerate(cols):
  r=by.get((l,m,p));
  if r and r['taxa_acerto']:vals[i,j]=float(r['taxa_acerto'])
fig,ax=plt.subplots(figsize=(15,10));im=ax.imshow(vals,cmap='RdYlGn',vmin=.5,vmax=.9,aspect='auto');ax.set_yticks(range(len(leagues)),leagues);ax.set_xticks(range(12),[m.replace('Finalizações','Final.').replace('Chutes no gol','Alvo').replace('Escanteios','Cant.')+'\n'+p for m,p in cols]);ax.set_title('Over histórico: referência congelada, sem nova reprodução',pad=18)
for i,l in enumerate(leagues):
 for j,(m,p) in enumerate(cols):
  r=by.get((l,m,p));t='N/D'
  if r and r['taxa_acerto']:t=f"{float(r['taxa_acerto']):.0%}\nn={r['sinais']} / j={r['partidas']}";t+= '*' if int(r['partidas'])<100 else ''
  ax.text(j,i,t,ha='center',va='center',fontsize=7)
fig.text(.02,.015,'n = sinais; j = partidas; * menos de 100 partidas: evidência limitada/pequena. IC95%, cobertura e denominadores no CSV complementar.\nUnder histórico N/D; as cores não representam novas regras nem autorização operacional.',fontsize=9);fig.tight_layout(rect=(0,.06,1,1));temp=P/'MAPA_OVER_REFERENCIA.pdf';fig.savefig(temp);plt.close(fig)
a=fitz.open(P/'MAPAS_DE_CALOR_OVER_UNDER.pdf');b=fitz.open(temp);a.insert_pdf(b);a.save(P/'MAPAS_temp.pdf');a.close();b.close();(P/'MAPAS_temp.pdf').replace(P/'MAPAS_DE_CALOR_OVER_UNDER.pdf');temp.unlink()
