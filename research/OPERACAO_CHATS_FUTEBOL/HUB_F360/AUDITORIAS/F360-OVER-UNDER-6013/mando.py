from pathlib import Path
import csv,unicodedata,re,collections
P=Path(__file__).parent;B=P.parent/'f360_fechamento_20_20261221/BASE_EXPERIMENTAL_ATUALIZADA_55COL.csv';base=list(csv.DictReader(B.open(encoding='utf-8-sig')));by={r['id_fonte']:r for r in base};rows=list(csv.DictReader((P/'AUDITORIA_INDIVIDUAL_HISTORICA.csv').open(encoding='utf-8-sig')));mk={'Gols':'gols','Finalizações':'finalizacoes','Chutes no gol':'chutes_no_alvo','Escanteios':'escanteios'};per={'FT':'jogo','1T':'1t','2T':'2t'}
def norm(s):return re.sub('[^a-z0-9]','', ''.join(c for c in unicodedata.normalize('NFD',s.lower()) if not unicodedata.combining(c))).replace('redbullbragantino','rbbragantino')
def mean(v):return sum(v)/len(v) if v else None
out=[]
for r in rows:
 if r['resultado']!='ERRO':continue
 target=by[r['id']];h=norm(target['mandante']);a=norm(target['visitante']);hs=[by[x] for x in r['historicos'].split(';') if x];metric=mk[r['mercado']];period=per[r['periodo']];d=dict(id=r['id'],data=r['data'],liga=r['liga'],mercado=r['mercado'],periodo=r['periodo'],lado='Over',linha=r['linha'],resultado='ERRO')
 for label,team,role in [('mandante',h,'mandante'),('visitante',a,'visitante')]:
  own=[];opp=[];byrole=[];dates=[]
  for x in hs:
   side='mandante' if norm(x['mandante'])==team else 'visitante' if norm(x['visitante'])==team else None
   if not side:continue
   other='visitante' if side=='mandante' else 'mandante';own.append(int(x[f'{metric}_{side}_{period}']));opp.append(int(x[f'{metric}_{other}_{period}']));dates.append(x['data'])
   if side==role:byrole.append(own[-1])
  d.update({label+'_n':len(own),label+'_media_pro':mean(own),label+'_media_contra':mean(opp),label+'_mesmo_mando_n':len(byrole),label+'_mesmo_mando_media':mean(byrole),label+'_real':int(target[f'{metric}_{role}_{period}']),label+'_ultima_data':max(dates) if dates else ''})
 out.append(d)
with (P/'Mando_ADVERSARIOS_ERROS.csv').open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,list(out[0]));w.writeheader();w.writerows(out)
print('Perfis de mando em',len(out),'errosOver;nao novas previsoes')
