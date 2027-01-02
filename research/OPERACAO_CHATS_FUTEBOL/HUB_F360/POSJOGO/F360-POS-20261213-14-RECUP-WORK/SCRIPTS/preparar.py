import pathlib,json,re,csv
P=pathlib.Path(__file__).parent;S=P/'source';src=json.load(open(S/'sources.json'));out=[];games=[]
for name,text in src.items():
 (S/name).write_text(text)
 if 'PREJOGO' not in name:continue
 day='13' if '20261213' in name else '14'
 for n,block in enumerate(re.split(r'(?m)^## ',text)[1:],1):
  m=re.match(r'(\d\d:\d\d) (?:BRT )?(.+) x (.+)',block.splitlines()[0]);assert m
  tm,h,a=m.groups();gid=f'F360-{day}DEC-{n:02}'
  ids=re.findall(r'([A-Za-z0-9]{8}):(2026-\d\d-\d\d)',block)
  g=dict(key=gid,data='2026-12-'+day,hora_prejogo=tm,mandante=h,visitante=a,historicos=ids)
  games.append(g)
  for line in block.splitlines():
   if not line.startswith('|') or line.startswith('|Mercado') or line.startswith('|---'):continue
   cells=line.strip('|').split('|')
   for per,cell in zip(['FT','1T','2T'],cells[1:]):
    r=re.match(r'([OU])([0-9.]+) (\d+)/(\d+) média ([0-9.]+)',cell);assert r or cell=='ABSTER'
    ds=[d for i,d in ids]
    out.append(dict(decisao_id=gid+'-'+per+'-'+cells[0],jogo_key=gid,data_prevista=g['data'],mandante_original=h,visitante_original=a,hora_original_brt=tm,mercado=cells[0],periodo=per,direcao=('Over' if r[1]=='O' else 'Under') if r else 'N/D',linha=r[2] if r else 'N/D',ocorrencias=r[3] if r else 'N/D',amostra=r[4] if r else 'N/D',media=r[5] if r else 'N/D',elite_original='SIM' if 'ELITE' in cell else 'NAO',sdd_original='BLOQUEADO_RECENCIA' if r else 'ABSTER',texto_congelado=cell,ultima_data_hist=max(ds) if ds else 'N/D',primeira_data_hist=min(ds) if ds else 'N/D',n_historicos=len(ids)))
assert len(games)==46 and len(out)==552 and sum(x['linha']!='N/D' for x in out)==505 and sum(x['elite_original']=='SIM' for x in out)==65
with open(S/'DECISOES_408_CONGELADAS.csv','w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
(S/'AGENDA_34.json').write_text(json.dumps(games,ensure_ascii=False,indent=2))
s=pathlib.Path('recuperacao12/consolidar.py').read_text().replace("BASE_EXPERIMENTAL_CP18_5879_55COL.csv","BASE_ORIGEM_5913_55COL.csv")
s=s.replace("aliases={'Al Nassr Riyadh':'Al Nassr'}","aliases={'Vitória de Guimarães':'Guimaraes'}")
s=s.replace("gs=[g for g in games if norm(g['mandante'])==norm(h) and norm(g['visitante'])==norm(a)]","gs=[g for g in games if norm(g['mandante'])==norm(h) and norm(g['visitante'])==norm(a)]")
s=s.replace("'2026-12-12'","g['data']").replace("DADOS_RECUPERADOS_20261212_55COL.csv","BASE_INCREMENTAL_55COL.csv").replace("AUDITORIA_408_FINAL.csv","AUDITORIA_INDIVIDUAL.csv")
s=s.replace("BASE_EXPERIMENTAL_F360_RECUP12DEZ_","BASE_EXPERIMENTAL_F360_1314DEZ_").replace("F360-POS-20261212-RECUP-WORK","F360-POS-20261213-14-RECUP-WORK")
s=s.replace("len(records)==34","len(records)==46").replace("'base_origem':5879","'base_origem':5913").replace("'esperados':34","'esperados':46").replace("'esperados_valores':816","'esperados_valores':1104")
s=s.replace("PREJOGO_ESTUDOS__F360-ESTUDO-20261212-CP18-RECENCIA.md","PREJOGO_ESTUDOS__F360-ESTUDO-20261213-CP18-RECENCIA.md")
s=s.replace("Valores em abas individuais; FT90 de Rosario calculado e identificado nas observações;", "24valores diretos nas abasFT1T2T;")
s=s.replace("recuperação12DEZ","recuperação13-14DEZ")
s=s.replace("'preliminary_provided_by_user':{'evaluated':153,'hits':108,'errors':45,'pending':201,'pending_by_market':{'Finalizações':68,'Chutes no gol':66,'Escanteios':65,'Gols':2}}","'preliminary_provided_by_user':{'evaluated':220,'hits':159,'errors':61,'pending':285}")
(P/'consolidar.py').write_text(s)
import shutil
shutil.copy('recuperacao12/out/BASE_EXPERIMENTAL_F360_RECUP12DEZ_5913_55COL.csv',S/'BASE_ORIGEM_5913_55COL.csv')
print([(g['key'],g['mandante'],g['visitante']) for g in games])
