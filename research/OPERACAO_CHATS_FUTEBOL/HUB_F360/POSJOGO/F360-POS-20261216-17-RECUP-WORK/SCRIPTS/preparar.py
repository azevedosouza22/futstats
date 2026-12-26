import pathlib,json,csv,re,shutil
P=pathlib.Path(__file__).parent;S=P/'source';o=[];games=[]
for n,s in json.load(open(S/'ORIGINAIS.json')).items():
 (S/n).write_bytes(s.encode())
 if not n.startswith('PREJOGO'):continue
 day='16' if '20261216' in n else '17'
 for i,block in enumerate(re.split(r'(?m)^## ',s)[1:],1):
  title=block.splitlines()[0];tm,h,a=re.match(r'(\d\d:\d\d) BRT (.+) x (.+?)(?: — .+)?$',title).groups()
  sim='SIMULACAO_TARDIA' in title;key=f'F360-{day}DEC-{i:02}';g=dict(key=key,data='2026-12-'+day,hora_prejogo=tm,mandante=h,visitante=a,classe='SIMULACAO_TARDIA' if sim else 'PREJOGO_DOCUMENTAL',historicos=re.findall(r'([A-Za-z0-9]{8}):(2026-\d\d-\d\d)',block));games.append(g)
  for line in block.splitlines():
   if not line.startswith('|') or line.startswith('|Mercado') or line.startswith('|---'):continue
   c=line.strip('|').split('|')
   for per,cell in zip(['FT','1T','2T'],c[1:]):
    m=re.match(r'([OU])([0-9.]+) (\d+)/(\d+) média ([0-9.]+)',cell);assert m or cell=='ABSTER'
    o.append(dict(decisao_id=key+'-'+per+'-'+c[0],jogo_key=key,data_prevista=g['data'],mandante_original=h,visitante_original=a,hora_original_brt=tm,mercado=c[0],periodo=per,direcao=('Over' if m[1]=='O' else 'Under') if m else 'N/D',linha=m[2] if m else 'N/D',ocorrencias=m[3] if m else 'N/D',amostra=m[4] if m else 'N/D',media=m[5] if m else 'N/D',elite_original='SIM' if 'ELITE' in cell else 'NAO',sdd_original='SIMULACAO_TARDIA' if sim else 'BLOQUEADO_RECENCIA' if m else 'ABSTER',texto_congelado=cell,classe_original=g['classe'],excluir_ranking_prejogo='SIM' if sim else 'NAO'))
assert len(o)==60 and len(games)==5
assert sum(x['linha']!='N/D' and x['classe_original']=='PREJOGO_DOCUMENTAL' for x in o)==37
assert sum(x['classe_original']=='SIMULACAO_TARDIA' for x in o)==12
with open(S/'DECISOES_408_CONGELADAS.csv','w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(o[0]));w.writeheader();w.writerows(o)
(S/'AGENDA_34.json').write_text(json.dumps(games,ensure_ascii=False,indent=2))
shutil.copy('recuperacao15/out/BASE_EXPERIMENTAL_F360_15DEZ_5961_55COL.csv',S/'BASE_ORIGEM_5961_55COL.csv')
s=pathlib.Path('recuperacao15/consolidar.py').read_text().replace('BASE_ORIGEM_5959_55COL.csv','BASE_ORIGEM_5961_55COL.csv').replace('F360-POS-20261215-RECUP-WORK','F360-POS-20261216-17-RECUP-WORK').replace('BASE_EXPERIMENTAL_F360_15DEZ_','BASE_EXPERIMENTAL_F360_1617DEZ_').replace('len(records)==2','len(records)==5').replace("'base_origem':5959","'base_origem':5961").replace("'esperados':2","'esperados':5").replace("'esperados_valores':48","'esperados_valores':120").replace('PREJOGO_ESTUDOS__F360-ESTUDO-20261215-5913-RECENCIA.md','PREJOGO_ESTUDOS__F360-ESTUDO-20261216-5961-RECENCIA.md').replace('recuperação15DEZ','recuperação16-17DEZ').replace("'evaluated':21,'hits':18,'errors':3,'pending':2","'evaluated':8,'hits':4,'errors':4,'pending':1")
(P/'consolidar.py').write_text(s)
print(json.dumps(games,ensure_ascii=False))
