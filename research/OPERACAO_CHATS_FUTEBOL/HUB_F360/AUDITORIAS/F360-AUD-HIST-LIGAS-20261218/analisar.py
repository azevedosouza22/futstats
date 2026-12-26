from pathlib import Path
import csv,json,hashlib,re,unicodedata,math,collections,datetime,itertools,os
import numpy as np
from scipy.stats import t,norm
O=Path(__file__).resolve().parent
B=Path(os.environ.get('F360_BASE_55COL',O/'fontes/BASE_EXPERIMENTAL_F360_1617DEZ_5966_55COL.csv'))
REC=Path(os.environ.get('F360_DOCUMENTAL_12_17',O/'fontes/AUDITORIA_CONSOLIDADA_12_17.csv'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def write(name,rows,fields=None):
 fields=fields or list(dict.fromkeys(k for r in rows for k in r))
 with (O/name).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
def js(name,value): (O/name).write_text(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
base=read(B);assert len(base)==5966 and len(base[0])==55 and sha(B)==json.loads((O/'PROTOCOLO.json').read_text())['source_base_sha256']
assert len({r['id_fonte'] for r in base})==5966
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
 if r['data']>'2026-12-17':errors.append('apos_corte')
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
 recent='REPLAY_12_17' if r['data']>='2026-12-12' else 'HISTORICO_ATE_11DEZ'
 fixture=dict(id=r['id'],data=r['data'],competicao_original=r['competicao'],competicao=r['comp'],liga=r['liga'],pais=r['pais'],temporada=r['temporada'],elegivel=int(eligible),motivo=reason,mandante=r['mandante'],visitante=r['visitante'],hist_mandante=len(home),hist_visitante=len(away),hist_ids=len(hist),alerta_data=int(r['alerta_data']),derivado=int(r['derivado']),defasagem_cadastro=gap('2026-12-18',r['data']),coorte=recent)
 fixtures.append(fixture)
 for p,m in itertools.product(PER,MET):
  values=[val(h,m,p) for h in hist] if eligible else []
  choices=[(line,sum(v>line for v in values)) for line in GRID[p][m] if sum(v>line for v in values)/len(values)>=.7] if values else []
  line,hits=choices[-1] if choices else (None,None)
  mean=math.floor(sum(values)/len(values)*10+.5)/10 if values else None
  elite=line is not None and len(values)==10 and hits>=9 and mean-line>=BUFFER[m]-1e-10
  row=dict(decisao_id=f"RETRO-{r['id']}-{p}-{MET[m]}",id=r['id'],data=r['data'],liga=r['liga'],temporada=r['temporada'],competicao=r['comp'],pais=r['pais'],mandante=r['mandante'],visitante=r['visitante'],mercado=m,periodo=p,direcao='Over' if line is not None else '',linha=line,metodo='ELITE' if elite else 'LV4_CONVENCIONAL',ocorrencias=hits,observados=len(values),frequencia=f'{hits}/{len(values)}' if hits is not None else 'SEM_SINAL',media=mean,margem=round(mean-line,4) if line is not None else None,historicos=';'.join(h['id'] for h in hist),ultima_data_hist=max((h['data'] for h in hist),default=''),ultima_data_titulo_hist=max((h['eff'] for h in hist),default=''),elegivel=int(eligible),motivo=reason or ('qualificado' if line is not None else 'frequencia_abaixo70'),coorte=recent,classe='REPRODUCAO_RETROSPECTIVA_NAO_PROSPECTIVA',defasagem_pior_equipe=max(gap(r['data'],home[-1]['data']),gap(r['data'],away[-1]['data'])) if eligible else None,n_hist_alerta_data=sum(h['alerta_data'] for h in hist),n_hist_derivados=sum(h['derivado'] for h in hist),target_derivado=int(r['derivado']))
  assert not eligible or all(h['data']<r['data'] and h['eff']<r['data'] for h in hist)
  pred.append(row)
 if eligible:
  parity.append(dict(id=r['id'],date=r['data'],competition=r['comp'],home=r['h'],away=r['a'],history=[dict(id=h['id'],date=h['data'],title=h['data_titulo_fonte'],home=h['h'],away=h['a'],values={p:{m:val(h,m,p) for m in MET} for p in PER}) for h in hist],expected=[{k:x[k] for k in ['mercado','periodo','linha','ocorrencias','observados','media']} for x in pred[-12:]]))
 history[r['comp']].append(r)
write('PREVISOES_RETROSPECTIVAS_CONGELADAS.csv',pred)
freeze=sha(O/'PREVISOES_RETROSPECTIVAS_CONGELADAS.csv');js('CHECKPOINT_CONGELAMENTO.json',dict(status='PREVISOES_CONGELADAS_ANTES_DA_LIQUIDACAO',rows=len(pred),eligible=sum(f['elegivel'] for f in fixtures),sha256=freeze,protocol_sha256=sha(O/'PROTOCOLO.json'),source_sha256=sha(B)))
js('paridade_input.json',parity)
# Segunda fase: carregar resultados somente depois de persistir as linhas congeladas.
for r in pred:
 actual=val(byid[r['id']],r['mercado'],r['periodo']);r['real']=actual
 r['resultado']='N/D' if not r['elegivel'] else 'ABSTER' if r['linha'] is None else 'ACERTO' if actual>r['linha'] else 'ERRO'
 r['desvio_real_media']=round(actual-r['media'],4) if r['media'] is not None else None
 r['distancia_real_linha']=actual-r['linha'] if r['linha'] is not None else None
 r['fonte']=byid[r['id']]['url_fonte']
write('AUDITORIA_INDIVIDUAL_HISTORICA.csv',pred)
write('CATALOGO_PARTIDAS.csv',fixtures)
recent=read(REC);assert len(recent)==1032 and collections.Counter(x['resultado'] for x in recent)=={'ACERTO':651,'ERRO':268,'ABSTER':113}
docs=[]
for x in recent:
 b=byid[x['jogo_id_flashscore']]
 row=dict(decisao_id=x['decisao_id'],id=b['id'],data=b['data'],liga=b['liga'],temporada=b['temporada'],competicao=b['comp'],pais=b['pais'],mercado=x['mercado'],periodo=x['periodo'],direcao=x['direcao'],linha=float(x['linha']) if x['linha'] not in ['N/D',''] else None,metodo='ELITE' if x['elite_original']=='SIM' or x['tipo']=='ELITE' else 'LV4_CONVENCIONAL',frequencia=f"{x['ocorrencias']}/{x['amostra']}" if x['ocorrencias'] not in ['N/D',''] else 'SEM_SINAL',resultado=x['resultado'],elegivel=1,coorte='DOCUMENTAL_12_17',classe=x['classe_temporal'],real=float(x['total_real']),media=float(x['media']) if x['media'] not in ['N/D',''] else None,defasagem_pior_equipe=float(x['dias_defasagem_pior_equipe']) if x.get('dias_defasagem_pior_equipe') not in ['',None,'N/D'] else None)
 if row['linha'] is not None:assert row['resultado']==('ACERTO' if row['real']>row['linha'] else 'ERRO')
 docs.append(row)
assert sum(x['metodo']=='ELITE' for x in docs if x['linha'] is not None)==105
write('AUDITORIA_DOCUMENTAL_12_17_PRESERVADA.csv',docs)
def wilson(a,n):
 if not n:return None,None
 z=1.959963984540054;p=a/n;den=1+z*z/n;c=(p+z*z/(2*n))/den;e=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
 return max(0,c-e),min(1,c+e)
def stats(rows):
 counts=collections.Counter(r['resultado'] for r in rows);valid=[r for r in rows if r['resultado'] in ['ACERTO','ERRO']];n=len(valid);a=counts['ACERTO'];lo,hi=wilson(a,n)
 grouped=collections.defaultdict(lambda:[0,0]);rates=[]
 for r in valid:grouped[r['id']][0]+=r['resultado']=='ACERTO';grouped[r['id']][1]+=1
 g=len(grouped);p=a/n if n else None;cl=ch=se=None
 if g>=30:
  se=math.sqrt(g/(g-1)*sum((aa-p*nn)**2 for aa,nn in grouped.values())/n**2);tc=t.ppf(.975,g-1);cl=max(0,p-tc*se);ch=min(1,p+tc*se)
  rates=[aa/nn for aa,nn in grouped.values()]
 eligible=sum(r['elegivel'] for r in rows)
 return dict(partidas_catalogadas=len(set(r['id'] for r in rows)),partidas_avaliadas=g,indicadores=len(rows),elegiveis=eligible,sinais=n+counts['VOID'],acertos=a,erros=counts['ERRO'],ABSTER=counts['ABSTER'],ND=counts['N/D'],VOID=counts['VOID'],taxa_acerto=p,taxa_erro=1-p if n else None,cobertura=n/eligible if eligible else None,cobertura_universo=n/len(rows) if rows else None,ic95_inf=lo,ic95_sup=hi,ic95_cluster_inf=cl,ic95_cluster_sup=ch,se_cluster=se,cluster_metodo='sandwich_partida_t' if g>=30 else 'N/D_menos30partidas',taxa_macro_partida=float(np.mean(rates)) if rates else None)
allrank=[]
DIMS=[('GERAL',[]),('LIGA',['liga']),('MERCADO',['mercado']),('PERIODO',['periodo']),('LIGA_MERCADO',['liga','mercado']),('LIGA_PERIODO',['liga','periodo']),('LIGA_MERCADO_PERIODO',['liga','mercado','periodo']),('FREQUENCIA',['frequencia']),('LIGA_FREQUENCIA',['liga','frequencia']),('TEMPORADA',['liga','temporada']),('MENSAL',['liga','mes']),('DIRECAO',['direcao']),('METODO_MERCADO',['mercado'])]
cohorts={'HISTORICO_ATE_11DEZ':[r for r in pred if r['coorte']=='HISTORICO_ATE_11DEZ'],'REPLAY_12_17':[r for r in pred if r['coorte']=='REPLAY_12_17'],'RETROSPECTIVO_TOTAL':pred,'DOCUMENTAL_12_17':docs}
for co,rows in cohorts.items():
 for r in rows:r['mes']=r['data'][:7]
 for scope in ['TOTAL_INCLUI_ELITE','LV4_CONVENCIONAL','ELITE']:
  selected=rows if scope=='TOTAL_INCLUI_ELITE' else [r for r in rows if r['metodo']==scope]
  for dim,keys in DIMS:
   if co=='RETROSPECTIVO_TOTAL' and dim=='MENSAL':continue
   groups=collections.defaultdict(list)
   for r in selected:groups[tuple(r[k] for k in keys)].append(r)
   if not keys and not groups:groups[()]=[]
   for key,rr in groups.items():allrank.append(dict(coorte=co,metodo=scope,dimensao=dim,**dict(zip(keys,key)),**stats(rr)))
def order(r):return -(r['taxa_acerto'] if r['taxa_acerto'] is not None else -1),-r['sinais']
groupkeys=['liga','mercado','periodo','frequencia','temporada','mes','direcao']
def rankkey(r):return (r['coorte'],r['dimensao'],*(r.get(k,'') for k in groupkeys))
denoms={rankkey(r):r for r in allrank if r['metodo']=='TOTAL_INCLUI_ELITE'}
for r in allrank:
 den=denoms.get(rankkey(r));r['cobertura_interna_grupo']=r['cobertura']
 if den:
  r['oportunidades_elegiveis_comuns']=den['elegiveis'];r['cobertura']=r['sinais']/den['elegiveis'] if den['elegiveis'] else None
  r['participacao_sinais_totais']=r['sinais']/den['sinais'] if den['sinais'] else None
write('RANKINGS_COMPLETOS.csv',allrank)
hist=[r for r in allrank if r['coorte']=='HISTORICO_ATE_11DEZ']
leagues=sorted([r for r in hist if r['metodo']=='TOTAL_INCLUI_ELITE' and r['dimensao']=='LIGA'],key=order)
write('RANKING_LIGAS_IC95.csv',sorted([r for r in allrank if r['dimensao']=='LIGA' and r['metodo']=='TOTAL_INCLUI_ELITE'],key=lambda r:(r['coorte'],order(r))))
write('RANKING_LIGA_MERCADO_PERIODO.csv',[r for r in allrank if r['dimensao'] in ['LIGA_MERCADO','LIGA_PERIODO','LIGA_MERCADO_PERIODO']])
write('RANKING_LV4_VS_ELITE.csv',[r for r in allrank if r['dimensao'] in ['GERAL','LIGA','METODO_MERCADO']])
write('RANKING_FREQUENCIA.csv',[r for r in allrank if r['dimensao'] in ['FREQUENCIA','LIGA_FREQUENCIA']])
write('EVOLUCAO_MENSAL_TEMPORADA.csv',[r for r in allrank if r['dimensao'] in ['MENSAL','TEMPORADA']])
catalog=[]
for comp,rrit in itertools.groupby(sorted(fixtures,key=lambda x:x['competicao']),lambda x:x['competicao']):
 rr=list(rrit);src=[byid[x['id']] for x in rr];ds=sorted(x['data'] for x in rr);gaps=[]
 for tm in set(x[k] for x in src for k in ['h','a']):
  dd=sorted(x['data'] for x in src if tm in [x['h'],x['a']]);gaps.extend(gap(d2,d1) for d1,d2 in zip(dd,dd[1:]))
 catalog.append(dict(competicao=comp,liga=rr[0]['liga'],pais=rr[0]['pais'],temporada=rr[0]['temporada'],partidas=len(rr),primeira_data=ds[0],ultima_data=ds[-1],dias_desde_ultima=gap('2026-12-18',ds[-1]),elegiveis=sum(x['elegivel'] for x in rr),sem_janela=sum(x['motivo']=='historico_5_5_8_insuficiente' for x in rr),excluidas=sum(bool(x['exclusao']) for x in src),incompletos=0,duplicacoes=0,alertas_data=sum(x['alerta_data'] for x in rr),derivados=sum(x['derivado'] for x in rr),intervalo_max_entre_jogos_equipe=max(gaps,default=None),rotulos_originais=';'.join(sorted({x['competicao'] for x in src}))))
write('CATALOGO_LIGAS_TEMPORADAS.csv',catalog)
# Diagnostico descritivo, sem selecao de novos sinais.
diagnostics=[];bestworst=[]
for lg in sorted({r['liga'] for r in pred}):
 rows=[r for r in pred if r['liga']==lg and r['coorte']=='HISTORICO_ATE_11DEZ'];mv=[r for r in leagues if r['liga']==lg][0]
 groups=[r for r in hist if r.get('liga')==lg and r['metodo']=='TOTAL_INCLUI_ELITE' and r['dimensao']=='LIGA_MERCADO' and r['sinais']]
 periods=[r for r in hist if r.get('liga')==lg and r['metodo']=='TOTAL_INCLUI_ELITE' and r['dimensao']=='LIGA_PERIODO' and r['sinais']]
 combos=[r for r in hist if r.get('liga')==lg and r['metodo']=='TOTAL_INCLUI_ELITE' and r['dimensao']=='LIGA_MERCADO_PERIODO' and r['partidas_avaliadas']>=30]
 if groups:
  best=min(groups,key=order);worst=max(groups,key=lambda x:x['taxa_erro']);absolute=max(groups,key=lambda x:x['erros']);bp=min(periods,key=order);wp=max(periods,key=lambda x:x['taxa_erro']);consistent=max(combos,key=lambda x:x['ic95_cluster_inf'] if x['ic95_cluster_inf'] is not None else -1) if combos else None
  bestworst.append(dict(liga=lg,melhor_mercado=best['mercado'],melhor_taxa=best['taxa_acerto'],melhor_n=best['sinais'],pior_mercado=worst['mercado'],pior_taxa_erro=worst['taxa_erro'],pior_n=worst['sinais'],maior_erros_absolutos_mercado=absolute['mercado'],maior_erros_absolutos=absolute['erros'],melhor_periodo=bp['periodo'],melhor_periodo_taxa=bp['taxa_acerto'],pior_periodo=wp['periodo'],pior_periodo_taxa=wp['taxa_acerto'],consistente=f"{consistent['mercado']} {consistent['periodo']}" if consistent else 'N/D',consistente_cluster_inf=consistent['ic95_cluster_inf'] if consistent else None,consistente_n=consistent['sinais'] if consistent else None))
 for market in MET:
  for result in ['ACERTO','ERRO']:
   ss=[x for x in rows if x['mercado']==market and x['resultado']==result]
   diagnostics.append(dict(liga=lg,mercado=market,resultado=result,n=len(ss),media_historica=np.mean([x['media'] for x in ss]).item() if ss else None,media_real=np.mean([x['real'] for x in ss]).item() if ss else None,desvio_medio=np.mean([x['desvio_real_media'] for x in ss]).item() if ss else None,media_linha=np.mean([x['linha'] for x in ss]).item() if ss else None,defasagem_media=np.mean([x['defasagem_pior_equipe'] for x in ss]).item() if ss else None))
write('MELHORES_PIORES_POR_LIGA.csv',bestworst);write('DIAGNOSTICO_ERROS.csv',diagnostics)
errmarket=sorted([r for r in hist if r['dimensao']=='LIGA_MERCADO' and r['metodo']=='TOTAL_INCLUI_ELITE'],key=lambda x:-(x['taxa_erro'] if x['taxa_erro'] is not None else -1));write('RANKING_TAXA_ERROS.csv',errmarket);write('RANKING_QUANTIDADE_ERROS.csv',sorted(errmarket,key=lambda x:-x['erros']))
recency=[]
for co in ['HISTORICO_ATE_11DEZ','DOCUMENTAL_12_17']:
 for lg in sorted({r['liga'] for r in cohorts[co]}):
  for interval,lo,hi in [('0_7',0,7),('8_14',8,14),('15_21',15,21),('22_35',22,35),('36mais',36,10000)]:
   rr=[r for r in cohorts[co] if r['liga']==lg and r.get('defasagem_pior_equipe') is not None and lo<=r['defasagem_pior_equipe']<=hi];recency.append(dict(coorte=co,liga=lg,defasagem_faixa=interval,**stats(rr)))
write('DEFASAGEM_DESCRITIVA.csv',recency)
sensitivity=[]
for name,rr in [('Todas_elegiveis',[r for r in pred if r['coorte']=='HISTORICO_ATE_11DEZ']),('Sem_alertas_data_no_alvo_e_historico',[r for r in pred if r['coorte']=='HISTORICO_ATE_11DEZ' and not byid[r['id']]['alerta_data'] and r['n_hist_alerta_data']==0]),('Sem_derivados_no_alvo_e_historico',[r for r in pred if r['coorte']=='HISTORICO_ATE_11DEZ' and not r['target_derivado'] and r['n_hist_derivados']==0])]:sensitivity.append(dict(analise=name,**stats(rr)))
write('SENSIBILIDADE_QUALIDADE.csv',sensitivity)
# Bootstrap de blocos por semana civil preserva sinais da partida e dependencia local entre jogos.
blockstats=[];rng=np.random.default_rng(18122026)
for co in ['HISTORICO_ATE_11DEZ','DOCUMENTAL_12_17']:
 for scope in ['TOTAL_INCLUI_ELITE','LV4_CONVENCIONAL','ELITE']:
  rows=[r for r in cohorts[co] if r['resultado'] in ['ACERTO','ERRO'] and (scope=='TOTAL_INCLUI_ELITE' or r['metodo']==scope)]
  groups=collections.defaultdict(lambda:[0,0])
  for r in rows:
   dt=date(r['data']);key=dt-datetime.timedelta(days=dt.weekday());groups[str(key)][0]+=r['resultado']=='ACERTO';groups[str(key)][1]+=1
  g=len(groups);ci=[None,None]
  if g>=20:
   ar=np.array(list(groups.values()));idx=rng.integers(g,size=(4000,g));sm=ar[idx].sum(axis=1);ci=np.quantile(sm[:,0]/sm[:,1],[.025,.975]).tolist()
  blockstats.append(dict(coorte=co,metodo=scope,blocos_semanais=g,replicacoes=4000 if g>=20 else 0,ic95_bloco_inf=ci[0],ic95_bloco_sup=ci[1],motivo='percentil_bootstrap_semana' if g>=20 else 'N/D_menos20blocos'))
write('ROBUSTEZ_BLOCOS_SEMANAIS.csv',blockstats)
# Contraste por liga com influencia conjunta por partida, preservando covariancia entre metodos.
comparisons=[]
for lg in sorted({r['liga'] for r in pred}):
 z=[r for r in hist if r['dimensao']=='LIGA' and r.get('liga')==lg]
 cc=next((r for r in z if r['metodo']=='LV4_CONVENCIONAL'),None);ee=next((r for r in z if r['metodo']=='ELITE'),None)
 if cc and ee and cc['se_cluster'] and ee['se_cluster']:
  delta=ee['taxa_acerto']-cc['taxa_acerto'];influence=collections.defaultdict(float)
  for r in cohorts['HISTORICO_ATE_11DEZ']:
   if r['liga']!=lg or r['resultado'] not in ['ACERTO','ERRO']:continue
   z=ee if r['metodo']=='ELITE' else cc;sign=1 if r['metodo']=='ELITE' else -1
   influence[r['id']]+=sign*((r['resultado']=='ACERTO')-z['taxa_acerto'])/z['sinais']
  G=len(influence);se=math.sqrt(G/(G-1)*sum(v*v for v in influence.values()));pv=2*t.sf(abs(delta/se),G-1)
  comparisons.append(dict(liga=lg,delta_elite_menos_convencional=delta,se_cluster_conjunto=se,partidas=G,ic95_delta_inf=delta-t.ppf(.975,G-1)*se,ic95_delta_sup=delta+t.ppf(.975,G-1)*se,p_aproximado=pv,limitacao='contraste sandwich conjunto por partida; selecoes diferentes e composicao nao ajustada; nao causal'))
if comparisons:
 so=sorted(enumerate(comparisons),key=lambda x:x[1]['p_aproximado']);running=1
 for rank,(i,r) in reversed(list(enumerate(so,1))):running=min(running,r['p_aproximado']*len(so)/rank);comparisons[i]['q_BH_exploratorio']=running
write('COMPARACOES_MULTIPLAS_EXPLORATORIAS.csv',comparisons)
summary=dict(base=5966,base_sha256=sha(B),raw_labels=len({r['competicao'] for r in base}),ligas=len({r['liga'] for r in base}),ligas_com_sinais=len([r for r in leagues if r['sinais']]),temporadas=len(catalog),season_labels=sorted({r['temporada'] for r in base}),partidas_elegiveis=sum(r['elegivel'] for r in fixtures),partidas_excluidas=len(issues),sem_historico=sum(r['motivo']=='historico_5_5_8_insuficiente' for r in fixtures),alertas_data=sum(r['alerta_data'] for r in base),checks=dict(checks),duplicate_ids=0,duplicate_fingerprints=0,missing_stats=0,freeze_sha256=freeze,protocol_sha256=sha(O/'PROTOCOLO.json'),cohorts={co:{scope:stats(rr if scope=='TOTAL_INCLUI_ELITE' else [r for r in rr if r['metodo']==scope]) for scope in ['TOTAL_INCLUI_ELITE','LV4_CONVENCIONAL','ELITE']} for co,rr in cohorts.items()},weekly=blockstats)
js('RESULTADOS.json',summary)
for co,rr in summary['cohorts'].items():
 den=rr['TOTAL_INCLUI_ELITE']['elegiveis']
 for scope,st in rr.items():
  st['cobertura_interna_grupo']=st['cobertura'];st['oportunidades_elegiveis_comuns']=den;st['cobertura']=st['sinais']/den if den else None
js('RESULTADOS.json',summary)
js('workbook_data.json',dict(summary=summary,leagues=leagues,catalog=catalog,bestworst=bestworst,rankings=allrank,diagnostics=diagnostics,sensitivity=sensitivity,weekly=blockstats,individual=pred,recent=docs,fixtures=fixtures))
assert sha(B)==summary['base_sha256']
print(json.dumps({k:v for k,v in summary.items() if k!='cohorts'},ensure_ascii=False));print(json.dumps(summary['cohorts'],ensure_ascii=False))
