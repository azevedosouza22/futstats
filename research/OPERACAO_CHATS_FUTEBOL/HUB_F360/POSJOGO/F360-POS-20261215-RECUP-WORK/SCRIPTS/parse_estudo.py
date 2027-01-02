import pathlib,re,csv,json,hashlib
p=pathlib.Path(__file__).parent;s=(p/'source/PREJOGO_ESTUDOS__F360-ESTUDO-20261215-5913-RECENCIA.md').read_text();out=[];games=[]
for n,block in enumerate(re.split(r'(?m)^## ',s)[1:],1):
 title=block.splitlines()[0];m=re.match(r'(\d\d:\d\d) (?:BRT )?(.+) x (.+)',title);assert m,title
 tm,h,a=m.groups();gid=f'F360-15DEC-{n:02}';games.append({'key':gid,'data':'2026-12-15','hora_prejogo':tm,'mandante':h,'visitante':a,'titulo':title})
 for line in block.splitlines():
  if not line.startswith('|') or line.startswith('|Mercado') or line.startswith('|---'):continue
  cells=line.strip('|').split('|');market=cells[0]
  for per,cell in zip(['FT','1T','2T'],cells[1:]):
   abst=cell.strip()=='ABSTER';r=re.match(r'([OU])([0-9.]+) (\d+)/(\d+) média ([0-9.]+)',cell)
   assert abst or r,cell
   out.append({'decisao_id':gid+'-'+per+'-'+market,'jogo_key':gid,'data_prevista':'2026-12-15','mandante_original':h,'visitante_original':a,'hora_original_brt':tm,'mercado':market,'periodo':per,'direcao':('Over' if r[1]=='O' else 'Under') if r else 'N/D','linha':r[2] if r else 'N/D','ocorrencias':r[3] if r else 'N/D','amostra':r[4] if r else 'N/D','media':r[5] if r else 'N/D','elite_original':'SIM' if 'ELITE' in cell else 'NAO','sdd_original':'ABSTER' if abst else 'BLOQUEADO_RECENCIA','texto_congelado':cell})
assert len(games)==2 and len(out)==24
assert sum(r['linha']!='N/D' for r in out)==23
assert sum(r['elite_original']=='SIM' for r in out)==2
with open(p/'source/DECISOES_408_CONGELADAS.csv','w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
(p/'source/AGENDA_34.json').write_text(json.dumps(games,ensure_ascii=False,indent=2));print(json.dumps({'jogos':len(games),'celulas':len(out),'sinais':23,'elite':2,'abster':1,'games':games},ensure_ascii=False))
