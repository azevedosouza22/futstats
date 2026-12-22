from pathlib import Path
import csv,json,math,hashlib,collections,itertools,datetime
import numpy as np
P=Path(__file__).parent;PR=json.loads((P/'PROTOCOLO.json').read_text());SPLIT=json.loads((P/'PARTICAO_TEMPORAL_CONGELADA.json').read_text());rng=np.random.default_rng(PR['seed']);B=P.parent/'f360_fechamento_20_20261221'
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def write(fn,rows):
 if not rows:return
 keys=list(dict.fromkeys(k for r in rows for k in r))
 with (P/fn).open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,keys);w.writeheader();w.writerows(rows)
def js(fn,obj):(P/fn).write_text(json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False))
def league(s):
 for k,v in [('premier','Premier League inglesa'),('bundes','Bundesliga'),('la liga','La Liga espanhola'),('ital','Serie A italiana'),('erediv','Eredivisie Holanda'),('turq','Super Lig Turquia'),('portug','Liga Portugal')]:
  if k in s.lower():return v
 return s
base=read(B/'BASE_EXPERIMENTAL_ATUALIZADA_55COL.csv');bybase={r['id_fonte']:r for r in base};MET={'Gols':'gols','Finalizações':'finalizacoes','Chutes no gol':'chutes_no_alvo','Escanteios':'escanteios'};PER={'FT':'jogo','1T':'1t','2T':'2t'}
hist=read(P/'AUDITORIA_INDIVIDUAL_HISTORICA.csv');fixtures=read(P/'CATALOGO_PARTIDAS.csv');byfix={r['id']:r for r in fixtures}
for r in hist:
 for k in ['linha','media','real','volatilidade','defasagem_pior_equipe','distancia_real_linha','desvio_real_media']:
  r[k]=float(r[k]) if r.get(k) not in ['',None] else None
 r['elegivel']=int(r['elegivel']);r['ocorrencias']=int(r['ocorrencias']) if r['ocorrencias'] else None;r['observados']=int(r['observados']);r['freq_valor']=r['ocorrencias']/r['observados'] if r['ocorrencias'] is not None else None;r['populacao']='RETROSPECTIVO';r['prova_prejogo']='NAO;REPLAY';r['linha_oferecida']='NAO_COMPROVADA';r['odd']='N/D';r['aposta_executada']='NAO_COMPROVADA'
sourceold=read(P.parent/'../recuperacao1617/out/AUDITORIA_CONSOLIDADA_12_17.csv');od={r['decisao_id']:r for r in sourceold}
rawdocs=read(B/'AUDITORIA_CONSOLIDADA_12_20_SEM18.csv');docs=[];post=[]
for x in rawdocs:
 id=x.get('id_flashscore','')
 if id not in bybase:post.append(x);continue
 b=bybase[id];fix=byfix[id];l=x['linha'];real=int(b[f"{MET[x['mercado']]}_total_{PER[x['periodo']]}"]);freq=x.get('frequencia','');n=int(float(od[x['decisao_id']]['amostra'])) if x['decisao_id'] in od and od[x['decisao_id']]['amostra'] not in ['','N/D'] else 10
 hit=int(float(freq)) if freq not in ['','N/D'] else None
 res=x['resultado'];direction=x.get('direcao','');line=float(l) if l not in ['','N/D'] else None
 if res in ['ACERTO','ERRO']:assert res==('ACERTO' if (real>line if direction=='Over' else real<line) else 'ERRO')
 r=dict(decisao_id=x['decisao_id'],id=id,data=b['data'],liga=fix['liga'],temporada=fix['temporada'],competicao=fix['competicao'],mandante=b['mandante'],visitante=b['visitante'],mercado=x['mercado'],periodo=x['periodo'],direcao=direction,linha=line,metodo=x['metodo'],ocorrencias=hit,observados=n,frequencia=f'{hit}/{n}' if hit is not None else 'SEM_SINAL',freq_valor=hit/n if hit is not None else None,resultado=res,real=real,elegivel=1,bloco_temporal=SPLIT[id],coorte='DOCUMENTAL_12_20_SEM18',populacao='DOCUMENTAL',classe='EXTRATOS_CONDICIONADOS' if b['data']=='2026-12-20' else 'DOCUMENTAL_NAO_HOMOLOGADO',prova_prejogo='TIMESTAMP_REFERIDO_SEM_HOMOLOGACAO_NATIVA',linha_oferecida='NAO_COMPROVADA',odd='N/D',aposta_executada='NAO_COMPROVADA',media=None,volatilidade=None,defasagem_pior_equipe=None,historicos='')
 if x['decisao_id'] in od:
  z=od[x['decisao_id']];r['media']=float(z['media']) if z['media'] not in ['','N/D'] else None;r['defasagem_pior_equipe']=float(z['dias_defasagem_pior_equipe']) if z.get('dias_defasagem_pior_equipe') not in ['',None,'N/D'] else None
 r['distancia_real_linha']=real-line if line is not None else None;docs.append(r)
assert collections.Counter(r['resultado'] for r in docs)==dict(ACERTO=1012,ERRO=360,ABSTER=164);assert len(post)==24
allrows=hist+docs;write('AUDITORIA_INDIVIDUAL_SINAIS.csv',allrows);write('CONTROLE_ADIADOS_HERDADO.csv',post)
js('CHECKPOINT_CP03.json',dict(status='POPULACOES_SEGREGADAS',retrospectivos=len(hist),documentais=len(docs),Under_retro=0,Under_documentais=sum(r['direcao']=='Under' for r in docs),adiados23_abster1=len(post)))
def wilson(a,n):
 if not n:return(None,None)
 z=1.959963984540054;p=a/n;den=1+z*z/n;c=(p+z*z/(2*n))/den;e=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den;return(max(0,c-e),min(1,c+e))
cache={};NBOOT=10000
def cluster(arr):
 key=tuple(map(tuple,arr.tolist()))
 if key in cache:return cache[key]
 g=len(arr)
 if g<10:return(None,None)
 # Exact nonparametric bootstrap: games with identical (wins,signals) vectors
 # are collapsed into categories; multinomial counts preserve its distribution.
 unique,cnt=np.unique(arr,axis=0,return_counts=True)
 weights=rng.multinomial(g,cnt/g,size=NBOOT)
 totals=weights@unique
 vals=totals[:,0]/totals[:,1]
 out=tuple(map(float,np.quantile(vals,[.025,.975])));cache[key]=out;return out
def stats(rows):
 c=collections.Counter(r['resultado'] for r in rows);ev=[r for r in rows if r['resultado'] in ['ACERTO','ERRO']];n=len(ev);a=c['ACERTO'];g=collections.defaultdict(lambda:[0,0])
 for r in ev:g[r['id']][0]+=r['resultado']=='ACERTO';g[r['id']][1]+=1
 lo,hi=wilson(a,n);bl,bh=cluster(np.array([g[k] for k in sorted(g)],dtype=float)) if g else (None,None)
 eligible=sum(r['elegivel'] for r in rows);part=len(g);rate=a/n if n else None
 return dict(partidas=part,partidas_catalogadas=len({r['id'] for r in rows}),sinais=n,acertos=a,erros=c['ERRO'],taxa_acerto=rate,taxa_erro=1-rate if rate is not None else None,ic95_inf=lo,ic95_sup=hi,ic95_cluster_inf=bl,ic95_cluster_sup=bh,ABSTER=c['ABSTER'],ND=c['N/D'],VOID=c['VOID'],cobertura=n/eligible if eligible else None,cobertura_partidas=part/len({r['id'] for r in rows}) if rows else None,taxa_abstencao=c['ABSTER']/eligible if eligible else None,amostra='PEQUENA' if part<30 else 'LIMITADA' if part<100 else 'INTERMEDIARIA' if part<300 else 'AMPLA',bootstrap='10000_por_partida' if bl is not None else 'N/D_menos10partidas')
cohorts={'RETROSPECTIVO_TOTAL':hist,'HISTORICO_ATE_11DEZ':[r for r in hist if r['data']<'2026-12-12'],'REPLAY_12_20_SEPARADO':[r for r in hist if r['data']>='2026-12-12'],'DOCUMENTAL_12_20_SEM18':docs,'DOCUMENTAL_20DEZ':[r for r in docs if r['data']=='2026-12-20']}
for block in ['DESENVOLVIMENTO','VALIDACAO','TESTE_FINAL']:cohorts[block]=[r for r in hist if r['bloco_temporal']==block]
for r in allrows:r['mes']=r['data'][:7];r['trimestre']=r['data'][:4]+'Q'+str((int(r['data'][5:7])-1)//3+1)
DIMS=[('GERAL',[]),('LIGA',['liga']),('MERCADO',['mercado']),('PERIODO',['periodo']),('MERCADO_PERIODO',['mercado','periodo']),('LIGA_MERCADO',['liga','mercado']),('LIGA_MERCADO_PERIODO',['liga','mercado','periodo']),('LINHA',['liga','mercado','periodo','linha']),('LINHA_FREQUENCIA',['liga','mercado','periodo','linha','frequencia']),('METODO',['metodo']),('METODO_MERCADO_PERIODO',['metodo','mercado','periodo']),('METODO_FREQUENCIA',['metodo','frequencia']),('FREQUENCIA',['frequencia']),('LIGA_FREQUENCIA',['liga','frequencia']),('TEMPORADA',['liga','temporada']),('MENSAL',['liga','mes']),('TRIMESTRE',['liga','trimestre'])]
rank=[]
for co,rows in cohorts.items():
 dims=DIMS if co in ['RETROSPECTIVO_TOTAL','DOCUMENTAL_12_20_SEM18','DOCUMENTAL_20DEZ'] else [x for x in DIMS if x[0] in ['GERAL','LIGA','MERCADO','PERIODO','MERCADO_PERIODO','FREQUENCIA','METODO','TEMPORADA']]
 for dim,keys in dims:
  selected=[r for r in rows if r['linha'] is not None] if dim in ['LINHA','LINHA_FREQUENCIA','FREQUENCIA','LIGA_FREQUENCIA','METODO_FREQUENCIA'] else rows
  groups=collections.defaultdict(list)
  for r in selected:groups[tuple(r[k] for k in keys)].append(r)
  if not keys:groups[()]=rows
  for kk,rr in groups.items():
   total_evaluated=sum(r['resultado'] in ['ACERTO','ERRO'] for r in rr);common_eligible=sum(r['elegivel'] for r in rr)
   for side in ['Over','Under']:
    # Abster/ND do motorOver nao sao sinaisUnder. Abster documental permanece sem lado.
    subset=[r for r in rr if r['direcao']==side or (r['populacao']=='RETROSPECTIVO' and side=='Over' and r['resultado'] in ['ABSTER','N/D'])]
    st=stats(subset);r=dict(coorte=co,dimensao=dim,lado=side,grupo=' | '.join(map(str,kk)) or 'GERAL',**dict(zip(keys,kk)),**st,participacao_selecao=st['sinais']/total_evaluated if total_evaluated else None,oportunidades_comuns=common_eligible,status_lado='REGRA_UNDER_NAO_IMPLEMENTADA' if not subset and side=='Under' and co not in ['DOCUMENTAL_12_20_SEM18','DOCUMENTAL_20DEZ'] else 'SEM_SINAIS' if not subset else 'OBSERVADO')
    if dim in ['LINHA','LINHA_FREQUENCIA'] and subset:
     ev=[x for x in subset if x['resultado'] in ['ACERTO','ERRO']];vv=[x['real'] for x in ev];dist=[abs(x['distancia_real_linha']) for x in ev if x['resultado']=='ERRO'];r.update(real_min=min(vv) if vv else None,real_q25=float(np.quantile(vv,.25)) if vv else None,real_mediana=float(np.median(vv)) if vv else None,real_q75=float(np.quantile(vv,.75)) if vv else None,real_max=max(vv) if vv else None,erros_ate1=sum(v<=1 for v in dist),erros_1a3=sum(1<v<=3 for v in dist),erros_maior3=sum(v>3 for v in dist))
    rank.append(r)
 print('Coorte processada',co,len(rank),flush=True);js('CHECKPOINT_SEGMENTACAO.json',dict(ultima_coorte=co,linhas=len(rank),bootstrap=NBOOT,algoritmo='multinomial de categorias de vetores de partida;distribuicao exata'))
rank.sort(key=lambda r:(r['coorte'],r['dimensao'],-(r['ic95_inf'] if r['ic95_inf'] is not None else -1),-(r['taxa_acerto'] if r['taxa_acerto'] is not None else -1)))
write('RANKINGS_COMPLETOS.csv',rank)
write('RANKING_OVER_UNDER_POR_LIGA.csv',[r for r in rank if r['dimensao'] in ['GERAL','LIGA']]);write('RANKING_POR_MERCADO_E_PERIODO.csv',[r for r in rank if r['dimensao'] in ['MERCADO','PERIODO','MERCADO_PERIODO','LIGA_MERCADO','LIGA_MERCADO_PERIODO']]);write('RANKING_POR_LINHA_E_FREQUENCIA.csv',[r for r in rank if r['dimensao'] in ['LINHA','LINHA_FREQUENCIA','FREQUENCIA','LIGA_FREQUENCIA']]);write('COMPARATIVO_LV4_ELITE.csv',[r for r in rank if r['dimensao'] in ['METODO','METODO_MERCADO_PERIODO','METODO_FREQUENCIA']]);write('VALIDACAO_TEMPORAL_WALK_FORWARD.csv',[r for r in rank if r['coorte'] in ['DESENVOLVIMENTO','VALIDACAO','TESTE_FINAL'] or r['dimensao'] in ['TEMPORADA','MENSAL','TRIMESTRE']]);
js('CHECKPOINT_CP04.json',dict(status='SEGMENTACAO_COMPLETA',linhas_ranking=len(rank),nao_comparar_coortes_sobrepostas=True))
# Contrastes por partida, incluindo correlacao entre os dois grupos.
def contrast(rows,group,keys=None,label=''):
 ev=[r for r in rows if r['resultado'] in ['ACERTO','ERRO'] and group(r) in [0,1]]
 strata=collections.defaultdict(lambda:{0:[],1:[]})
 for r in ev:strata[tuple(r[k] for k in keys) if keys else ()][group(r)].append(r)
 shared={k:v for k,v in strata.items() if len(v[0])>=(5 if keys else 1) and len(v[1])>=(5 if keys else 1)}
 if not shared:return dict(contraste=label,status='N/D_SEM_SUPORTE_COMUM',estratos=0,diferenca=None,ic95_inf=None,ic95_sup=None,p=None)
 games=sorted({r['id'] for v in shared.values() for rr in v.values() for r in rr});gi={id:i for i,id in enumerate(games)};K=len(shared);G=len(games);wins=np.zeros((G,2,K));tot=np.zeros((G,2,K))
 for k,vs in enumerate(shared.values()):
  for side,rr in vs.items():
   for r in rr:tot[gi[r['id']],side,k]+=1;wins[gi[r['id']],side,k]+=r['resultado']=='ACERTO'
 means=wins.sum(axis=0)/tot.sum(axis=0);delta=float(np.mean(means[1]-means[0]));bs=[]
 from scipy.sparse import csr_matrix
 wp=csr_matrix(wins.reshape(G,2*K));tp=csr_matrix(tot.reshape(G,2*K))
 for start in range(0,NBOOT,100):
  # exactly G matches resampled, all signals from a selected match remain together.
  weights=rng.multinomial(G,np.full(G,1/G),size=min(100,NBOOT-start));aa=np.asarray(weights@wp).reshape(-1,2,K);nn=np.asarray(weights@tp).reshape(-1,2,K)
  ok=np.all(nn>0,axis=(1,2));rr=aa[ok]/nn[ok];bs.extend(np.mean(rr[:,1,:]-rr[:,0,:],axis=1))
 if len(bs)<1000:return dict(contraste=label,status='N/D_REPLICAS_VALIDAS_INSUFICIENTES',estratos=K,partidas=G,diferenca=delta,ic95_inf=None,ic95_sup=None,p=None)
 bs=np.array(bs);lo,hi=map(float,np.quantile(bs,[.025,.975]));p=float((np.sum(np.abs(bs-delta)>=abs(delta))+1)/(len(bs)+1))
 return dict(contraste=label,status='EXPLORATORIO_AMOSTRA_PEQUENA' if G<30 else 'ESTIMADO',estratos=K,partidas=G,n0=int(tot[:,0,:].sum()),n1=int(tot[:,1,:].sum()),taxa_padronizada0=float(means[0].mean()),taxa_padronizada1=float(means[1].mean()),diferenca=delta,ic95_inf=lo,ic95_sup=hi,p=p,replicas_validas=len(bs),ajuste='pesos iguais nos estratos comuns' if keys else 'contraste bruto;composicao nao controlada')
contrasts=[]
for block in ['DESENVOLVIMENTO','VALIDACAO','TESTE_FINAL']:
 rr=cohorts[block];r=contrast(rr,lambda r:1 if r['freq_valor'] is not None and r['freq_valor']>=.9 else 0 if r['freq_valor'] is not None and .7<=r['freq_valor']<=.8 else -1,['liga','mercado','periodo','linha'],label='H1_90_100menos70_80_'+block);r['bloco']=block;contrasts.append(r)
 r=contrast(rr,lambda r:1 if r['metodo']=='ELITE' else 0,['liga','mercado','periodo','linha','frequencia'],label='H2_Elite_menosConvencional_'+block);r['bloco']=block;contrasts.append(r)
for co in ['DOCUMENTAL_20DEZ','DOCUMENTAL_12_20_SEM18']:
 rr=cohorts[co];r=contrast(rr,lambda r:1 if r['direcao']=='Over' else 0 if r['direcao']=='Under' else -1,label='Over_menosUnder_'+co);r['bloco']='DOCUMENTAL';contrasts.append(r)
 if co=='DOCUMENTAL_20DEZ':
  r=contrast([r for r in rr if r['id']!='ERRNfIoB'],lambda r:1 if r['direcao']=='Over' else 0 if r['direcao']=='Under' else -1,label='Over_menosUnder_20SEM_BRIGHTON');r['bloco']='SENSIBILIDADE_DOCUMENTAL';contrasts.append(r)
# Add explicit impossibility rather than fabricating Under history.
contrasts.append(dict(contraste='Over_menosUnder_HISTORICO',status='N/D_REGRA_UNDER_AUSENTE',diferenca=None,ic95_inf=None,ic95_sup=None,p=None,bloco='RETROSPECTIVO'))
valid=[(i,r['p']) for i,r in enumerate(contrasts) if r.get('p') is not None];m=len(valid);ordered=sorted(valid,key=lambda x:x[1]);q=1
for j,(idx,p) in reversed(list(enumerate(ordered,1))):q=min(q,p*m/j);contrasts[idx]['q_BH']=q;contrasts[idx]['familia_BH']='9contrastes_predeclarados_existentes;suportes_diferentes'
write('ANALISE_ROBUSTEZ_IC95.csv',contrasts)
# Same frozen Over lines: Under complement is a diagnostic identity, never selected performance.
cf=[]
for co in ['RETROSPECTIVO_TOTAL','TESTE_FINAL']:
 rr=[r for r in cohorts[co] if r['resultado'] in ['ACERTO','ERRO']];a=sum(r['resultado']=='ACERTO' for r in rr);cf.append(dict(coorte=co,partidas=len({r['id'] for r in rr}),sinais=len(rr),Over_acertos=a,Under_complemento_acertos=len(rr)-a,Under_complemento_taxa=(len(rr)-a)/len(rr),classe='CONTRAFACTUAL_MESMA_LINHA;COMPLEMENTO_TAUTOLOGICO;NAO_SINAL_DO_MODELO'))
write('CONTRAFACTUAL_MESMA_LINHA.csv',cf)
# Errors: actual distances and volatility; no claim of causal explanation.
errors=[]
for r in allrows:
 if r['resultado']!='ERRO':continue
 dist=abs(r['distancia_real_linha']);errors.append(dict(populacao=r['populacao'],id=r['id'],liga=r['liga'],mercado=r['mercado'],periodo=r['periodo'],lado=r['direcao'],linha=r['linha'],frequencia=r['frequencia'],metodo=r['metodo'],real=r['real'],media_historica=r.get('media'),distancia=dist,margem='ATE1' if dist<=1 else '1A3' if dist<=3 else 'MAIOR3',volatilidade=r.get('volatilidade'),defasagem=r.get('defasagem_pior_equipe'),bloco=r['bloco_temporal']))
write('ERROS_INDIVIDUAIS.csv',errors)
# Sensitivity: preserve all model rules; just describe audit strata.
sens=[]
for label,rr in [('HISTORICO_SEM_ALERTA_DATA',[r for r in hist if r['n_hist_alerta_data']=='0']),('HISTORICO_SEM_DERIVADOS',[r for r in hist if r['n_hist_derivados']=='0' and r['target_derivado']=='0']),('HISTORICO_RECENCIA_ATE14',[r for r in hist if r['defasagem_pior_equipe'] is not None and r['defasagem_pior_equipe']<=14]),('DOCUMENTAL20_SEM_BRIGHTON',[r for r in cohorts['DOCUMENTAL_20DEZ'] if r['id']!='ERRNfIoB'])]:sens.append(dict(cenario=label,**stats(rr)))
write('SENSIBILIDADE_QUALIDADE.csv',sens)
# Operational evidence is an independent population, not joined to replay signals.
ledger=P.parent.parent/'missao26/out/APOSTAS_COMPROVADAS.jsonl'
if ledger.exists():(P/'APOSTAS_DOCUMENTADAS_SEPARADAS.jsonl').write_bytes(ledger.read_bytes())
summary={co:stats(rr) for co,rr in cohorts.items()};js('RESULTADOS.json',dict(status='AUDITORIA_EXECUTADA;COMPARACAO_HISTORICA_UNDER_NAO_IDENTIFICAVEL',base6013_preservada=True,source_sha256=PR['source_base_sha256'],ligas_catalogadas=len({f['liga'] for f in fixtures}),ligas_elegiveis=len({f['liga'] for f in fixtures if f['elegivel']=='1'}),elegiveis=sum(f['elegivel']=='1' for f in fixtures),inelegiveis=sum(f['elegivel']!='1' for f in fixtures),under_retro=0,under_documentais=45,under_dias=1,prova_prejogo_homologada=0,modelos_alterados=False,resumos=summary,contrastes=contrasts,limites=['Under historico sem implementacao','DocumentalUnder restrito20/12','Teste temporal retrospectivo ja publico;nao prospectivo inedito','Dados vintage nao autenticados','Protocolos documentais e historicos heterogeneos']))
# Compact workbook main tables, full individual audit remains in CSV.
mainrank=[r for r in rank if r['coorte'] in ['RETROSPECTIVO_TOTAL','DOCUMENTAL_20DEZ','DOCUMENTAL_12_20_SEM18'] and r['dimensao'] not in ['MENSAL','TRIMESTRE','LINHA_FREQUENCIA']]
js('workbook_data.json',dict(rankings=mainrank,temporal=[r for r in rank if r['coorte'] in ['DESENVOLVIMENTO','VALIDACAO','TESTE_FINAL']],linhas=[r for r in rank if r['coorte']=='RETROSPECTIVO_TOTAL' and r['dimensao']=='LINHA_FREQUENCIA' and r['lado']=='Over'],robustez=contrasts,sensibilidade=sens,resumo=summary,catalogo=fixtures,contrafactual=cf))
for cp in ['CP05','CP06','CP07','CP08']:js('CHECKPOINT_'+cp+'.json',dict(status='CONCLUIDO_COM_LIMITES_EXPLICITOS',under_retro=0,rankings=len(rank),bootstrap=10000,seed=PR['seed'],resumos=summary))
print(json.dumps(dict(resumos=summary,contrastes=contrasts,rankings=len(rank),workbook_rows=len(mainrank)),ensure_ascii=False,indent=2))
