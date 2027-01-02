from pathlib import Path
import csv,json,hashlib,re,unicodedata,math,collections,datetime,itertools,os
import numpy as np
from scipy.stats import t,norm
O=Path(__file__).resolve().parent
B=Path(os.environ.get('F360_BASE_55COL',O.parent/'f360_fechamento_20_20261221/BASE_EXPERIMENTAL_ATUALIZADA_55COL.csv'))
REC=Path(os.environ.get('F360_DOCUMENTAL_12_17',O/'fontes/AUDITORIA_CONSOLIDADA_12_17.csv'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def write(name,rows,fields=None):
 fields=fields or list(dict.fromkeys(k for r in rows for k in r))
 with (O/name).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
def js(name,value): (O/name).write_text(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
base=read(B);assert len(base)==6013 and len(base[0])==55 and sha(B)==json.loads((O/'PROTOCOLO.json').read_text())['source_base_sha256']
assert len({r['id_fonte'] for r in base})==6013
MET={'Gols':'gols','Finalizações':'finalizacoes','Chutes no gol':'chutes_no_alvo','Escanteios':'escanteios'}
PER={'FT':'jogo','1T':'1t','2T':'2t'}
GRID={'FT':{'Gols':[1.5,2.5,3.5],'Finalizações':[20.5,22.5,24.5,26.5],'Chutes no gol':[5.5,6.5,7.5,8.5],'Escanteios':[6.5,7.5,8.5,9.5]},'1T':{'Gols':[.5,1.5,2.5],'Finalizações':[8.5,10.5,12.5],'Chutes no gol':[2.5,3.5,4.5],'Escanteios':[2.5,3.5,4.5,5.5]},'2T':{'Gols':[.5,1.5,2.5],'Finalizações':[9.5,11.5,13.5],'Chutes no gol':[2.5,3.5,4.5],'Escanteios':[2.5,3.5,4.5,5.5]}}
BUFFER={'Gols':.8,'Finalizações':3,'Chutes no gol':1.5,'Escanteios':2}
ALIAS={'Brasileirão':'Brasileirão Série A 2026','Argentina':'Primera División Argentina 2026','Bundesliga':'Bundesliga 2026/27','Eliteserien':'Eliteserien Noruega 2026','La Liga':'La Liga espanhola 2026/27','Ligue 1':'Ligue 1 francesa 2026/27','MLS':'MLS 2026','Premier League':'Premier League inglesa 2026/27','Saudi Pro League':'Saudi Pro League 2026/27','Serie A italiana':'Serie A italiana 2026/27'}
COUNTRY={'Brasileirão Série A':'Brasil','Primera División Argentina':'Argentina','Bundesliga':'Alemanha','Eliteserien Noruega':'Noruega','La Liga espanhola':'Espanha','Liga Portugal':'Portugal','Ligue 1 francesa':'França','MLS':'Estados Unidos/Canadá','Premier League inglesa':'Inglaterra','Saudi Pro League':'Arábia Saudita','Serie A italiana':'Itália','Super Lig Turquia':'Turquia','Superliga Dinamarca':'Dinamarca','Eredivisie Holanda':'Holanda','Liga Europa':'Europa (multinacional)'}
def team(s,comp):
 n=''.join(c for c in unicodedata.normalize('NFD',s.lower()) if not unicodedata.combining(c))
 n=re.sub('[^a-z0-9]+',' ',n).strip()
 if comp.startswith('Brasileirão'):n={'red bull bragantino':'rb bragantino'}.get(n,n)
 return n
def date(s):return datetime.date.fromisoformat(s)
def gap(a,b):return (date(a)-date(b)).days
def val(r,m,p):return int(r[f'{MET[m]}_total_{PER[p]}'])
catalog=[];issues=[];finger=collections.defaultdict(list);checks=collections.Counter()
for r in base:
 r['id']=r['id_fonte'];r['comp']=ALIAS.get(r['competicao'],r['competicao'])
 split=re.match(r'^(.*?) (20\d\d(?:/\d\d)?)$',r['comp'])
 r['liga'],r['temporada']=(split.groups() if split else (r['comp'],'N/D'))
 r['pais']=COUNTRY.get(r['liga'],'N/D');r['h']=team(r['mandante'],r['comp']);r['a']=team(r['visitante'],r['comp'])
 title=r['data_titulo_fonte'];r['eff']=max(r['data'],title) if re.match(r'^\d{4}-\d\d-\d\d$',title) else r['data']
 r['alerta_data']=title not in ['', 'N/D', r['data']]
 r['derivado']=bool(re.search(r'calculad|derivad|FT90.*soma',r['observacoes'],re.I))
 errors=[]
 for m in MET:
  for p in PER:
   cols=[f'{MET[m]}_{side}_{PER[p]}' for side in ['mandante','visitante','total']]
   if not all(re.match(r'^\d+$',r[k]) for k in cols):errors.append('estatistica_incompleta');continue
   h,a,tot=map(lambda k:int(r[k]),cols);checks['soma_equipes']+=1
   if h+a!=tot:errors.append('soma_equipes')
  for side in ['mandante','visitante']:
   checks['soma_periodos']+=1
   if int(r[f'{MET[m]}_{side}_jogo'])!=int(r[f'{MET[m]}_{side}_1t'])+int(r[f'{MET[m]}_{side}_2t']):errors.append('soma_periodos')
 for side in ['mandante','visitante']:
  for p in PER.values():
   checks['alvo_menor_finalizacoes']+=1
   if int(r[f'chutes_no_alvo_{side}_{p}'])>int(r[f'finalizacoes_{side}_{p}']):errors.append('alvo_maior_finalizacoes')
 if r['data']>'2026-12-20':errors.append('apos_corte')
 if 'all-stars' in (r['mandante']+' '+r['visitante']).lower():errors.append('all_stars_fora_competicao')
 if r['temporada']=='N/D':errors.append('temporada_nao_documentada')
 if r['h']==r['a']:errors.append('identidade_ambigua')
 r['exclusao']=';'.join(sorted(set(errors)))
 fingerprint=(r['comp'],r['data'],r['h'],r['a']);finger[fingerprint].append(r['id'])
 if errors:issues.append(dict(id=r['id'],competicao=r['competicao'],data=r['data'],motivo=r['exclusao']))
assert not any(len(v)>1 for v in finger.values()),'Duplicacoes de identidade requerem revisao'
byid={r['id']:r for r in base}
write('MAPEAMENTO_COMPETICOES.csv',[dict(rotulo_original=k,rotulo_analitico=v,fonte='aliases documentados analisar.py 27NOV e CP04-16; somente vista') for k,v in ALIAS.items()])
write('EXCLUSOES.csv',issues)
pred=[];fixtures=[];parity=[]
history=collections.defaultdict(list)
for r in sorted(base,key=lambda x:(x['data'],x['id'])):
 prior=[h for h in history[r['comp']] if h['eff']<r['data'] and not h['exclusao']]
 home=[h for h in prior if r['h'] in [h['h'],h['a']]][-5:]
 away=[h for h in prior if r['a'] in [h['h'],h['a']]][-5:]
 hist=list({h['id']:h for h in home+away}.values())
 eligible=not r['exclusao'] and len(home)==len(away)==5 and len(hist)>=8
 reason=r['exclusao'] or ('' if eligible else 'historico_5_5_8_insuficiente')
 recent='REPLAY_12_20' if r['data']>='2026-12-12' else 'HISTORICO_ATE_11DEZ'
 fixture=dict(id=r['id'],data=r['data'],competicao_original=r['competicao'],competicao=r['comp'],liga=r['liga'],pais=r['pais'],temporada=r['temporada'],elegivel=int(eligible),motivo=reason,mandante=r['mandante'],visitante=r['visitante'],hist_mandante=len(home),hist_visitante=len(away),hist_ids=len(hist),alerta_data=int(r['alerta_data']),derivado=int(r['derivado']),defasagem_cadastro=gap('2026-12-21',r['data']),coorte=recent)
 fixtures.append(fixture)
 for p,m in itertools.product(PER,MET):
  values=[val(h,m,p) for h in hist] if eligible else []
  choices=[(line,sum(v>line for v in values)) for line in GRID[p][m] if sum(v>line for v in values)/len(values)>=.7] if values else []
  line,hits=choices[-1] if choices else (None,None)
  mean=math.floor(sum(values)/len(values)*10+.5)/10 if values else None
  elite=line is not None and len(values)==10 and hits>=9 and mean-line>=BUFFER[m]-1e-10
  row=dict(volatilidade=float(np.std(values,ddof=1)) if len(values)>1 else None,historico_min=min(values) if values else None,historico_max=max(values) if values else None,decisao_id=f"RETRO-{r['id']}-{p}-{MET[m]}",id=r['id'],data=r['data'],liga=r['liga'],temporada=r['temporada'],competicao=r['comp'],pais=r['pais'],mandante=r['mandante'],visitante=r['visitante'],mercado=m,periodo=p,direcao='Over' if line is not None else '',linha=line,metodo='ELITE' if elite else 'LV4_CONVENCIONAL',ocorrencias=hits,observados=len(values),frequencia=f'{hits}/{len(values)}' if hits is not None else 'SEM_SINAL',media=mean,margem=round(mean-line,4) if line is not None else None,historicos=';'.join(h['id'] for h in hist),ultima_data_hist=max((h['data'] for h in hist),default=''),ultima_data_titulo_hist=max((h['eff'] for h in hist),default=''),elegivel=int(eligible),motivo=reason or ('qualificado' if line is not None else 'frequencia_abaixo70'),coorte=recent,classe='REPRODUCAO_RETROSPECTIVA_NAO_PROSPECTIVA',defasagem_pior_equipe=max(gap(r['data'],home[-1]['data']),gap(r['data'],away[-1]['data'])) if eligible else None,n_hist_alerta_data=sum(h['alerta_data'] for h in hist),n_hist_derivados=sum(h['derivado'] for h in hist),target_derivado=int(r['derivado']))
  assert not eligible or all(h['data']<r['data'] and h['eff']<r['data'] for h in hist)
  pred.append(row)
 if eligible:
  parity.append(dict(id=r['id'],date=r['data'],competition=r['comp'],home=r['h'],away=r['a'],history=[dict(id=h['id'],date=h['data'],title=h['data_titulo_fonte'],home=h['h'],away=h['a'],values={p:{m:val(h,m,p) for m in MET} for p in PER}) for h in hist],expected=[{k:x[k] for k in ['mercado','periodo','linha','ocorrencias','observados','media']} for x in pred[-12:]]))
 history[r['comp']].append(r)
write('PREVISOES_RETROSPECTIVAS_CONGELADAS.csv',pred)
freeze=sha(O/'PREVISOES_RETROSPECTIVAS_CONGELADAS.csv');js('CHECKPOINT_CONGELAMENTO.json',dict(status='PREVISOES_CONGELADAS_ANTES_DA_LIQUIDACAO',rows=len(pred),eligible=sum(f['elegivel'] for f in fixtures),sha256=freeze,protocol_sha256=sha(O/'PROTOCOLO.json'),source_sha256=sha(B)))
js('paridade_input.json',parity)
# Segunda fase: carregar resultados somente depois de persistir as linhas congeladas.
split_plan=json.loads((O/'PARTICAO_TEMPORAL_CONGELADA.json').read_text())
for r in pred:
 actual=val(byid[r['id']],r['mercado'],r['periodo']);r['real']=actual
 r['resultado']='N/D' if not r['elegivel'] else 'ABSTER' if r['linha'] is None else 'ACERTO' if actual>r['linha'] else 'ERRO'
 r['desvio_real_media']=round(actual-r['media'],4) if r['media'] is not None else None
 r['distancia_real_linha']=actual-r['linha'] if r['linha'] is not None else None
 r['fonte']=byid[r['id']]['url_fonte'];r['bloco_temporal']=split_plan[r['id']]
write('AUDITORIA_INDIVIDUAL_HISTORICA.csv',pred)
write('CATALOGO_PARTIDAS.csv',fixtures)

js('CHECKPOINT_CP02.json',dict(status='REPRODUCAO_CONGELADA_E_LIQUIDADA',jogos_elegiveis=sum(f['elegivel'] for f in fixtures),sinais=sum(r['linha'] is not None for r in pred),Under=0,sem_regra_Under=True,checks=dict(checks)))
print(json.dumps(dict(jogos=len(base),elegiveis=sum(f['elegivel'] for f in fixtures),sinais=sum(r['linha'] is not None for r in pred),acertos=sum(r['resultado']=='ACERTO' for r in pred),erros=sum(r['resultado']=='ERRO' for r in pred),abster=sum(r['resultado']=='ABSTER' for r in pred),nd=sum(r['resultado']=='N/D' for r in pred))))
