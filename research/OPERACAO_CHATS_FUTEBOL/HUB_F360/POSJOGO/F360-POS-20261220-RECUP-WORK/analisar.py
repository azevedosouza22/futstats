from pathlib import Path
import csv,json,hashlib,collections,math,unicodedata,datetime
import numpy as np
P=Path(__file__).parent;OLD=P.parent/'f360_fechamento_1819_20261219';H=P.parent/'f360_historica_20261218'
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def write(fn,rr):
 if not rr:return
 keys=list(dict.fromkeys(k for r in rr for k in r))
 with (P/fn).open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,keys);w.writeheader();w.writerows(rr)
def norm(s):return ''.join(c for c in unicodedata.normalize('NFKD',s.lower()) if c.isalnum())
def league(s):
 for a,b in [('premier','Premier League'),('bundes','Bundesliga'),('la liga','La Liga'),('ital','Serie A'),('turq','Super Lig Turquia'),('erediv','Eredivisie'),('portug','Liga Portugal')]:
  if a in s.lower():return b
 return s
basepath=OLD/'BASE_EXPERIMENTAL_ATUALIZADA_55COL.csv';raw=basepath.read_bytes();assert hashlib.sha256(raw).hexdigest()=='7c528352cd60010a4c38626456ff6e5ec804eb98a6dde56796b64d4d6fb4d099';base=read(basepath);assert len(base)==5996 and len(base[0])==55
ms=[json.loads(p.read_text()) for p in (P/'coletas').glob('*.json')];by={m['id']:m for m in ms};assert len(ms)==17
for m in ms:
 for per in ['FT','1T','2T']:
  for k in ['gols','finalizacoes','alvo','escanteios']:assert len(m[per][k])==2 and all(isinstance(v,int) and v>=0 for v in m[per][k])
  assert all(m[per]['alvo'][t]<=m[per]['finalizacoes'][t] for t in range(2))
 for k in ['gols','finalizacoes','alvo','escanteios']:
  for t in range(2):assert m['FT'][k][t]==m['1T'][k][t]+m['2T'][k][t]
new=[];inclusions=[];ids={r['id_fonte'] for r in base};composites={(r['data'],norm(r['mandante']),norm(r['visitante'])) for r in base}
for m in sorted(ms,key=lambda m:m['id']):
 dup=m['id'] in ids or (m['data'],norm(m['mandante']),norm(m['visitante'])) in composites
 inclusions.append(dict(id=m['id'],mandante=m['mandante'],visitante=m['visitante'],status='REJEITADA_DUPLICIDADE' if dup else 'INCLUIDA_COMPLETA',data=m['data']))
 if dup:continue
 r=dict.fromkeys(base[0],'');r.update(id_fonte=m['id'],tipo_amostra='BASE_EXPERIMENTAL_F360_PESQUISA',equipe_amostra='N/D',competicao=m['competicao'],data=m['data'],data_titulo_fonte=m['data'],hora_exibida_fonte='',fuso_horario_fonte='America/Sao_Paulo',divergencia_data='nao',mandante=m['mandante'],visitante=m['visitante'],fonte=m['fonte'],url_fonte=m['url'],sofascore_status='NAO_NECESSARIO',observacoes='24 valores diretos FT90/1T/2T;consulta '+m['consulta_utc']+';sem valores derivados,prorrogacao ou penaltis;nao promover producao;bloqueio recencia mantido')
 pre=m['url'].split('/?mid=')[0]
 for per,suf,slug in [('FT','jogo','total'),('1T','1t','1o-tempo'),('2T','2t','2o-tempo')]:
  # Os tres hrefs foram observados e acessados na interface durante a coleta.
  url=pre+'/resumo/estatisticas/'+slug+'/?mid='+m['id']
  if per=='FT':r['url_fonte']=url
  else:r['url_fonte_'+suf]=url
  for mk,col in [('gols','gols'),('finalizacoes','finalizacoes'),('alvo','chutes_no_alvo'),('escanteios','escanteios')]:
   h,a=m[per][mk];r[f'{col}_mandante_{suf}']=h;r[f'{col}_visitante_{suf}']=a;r[f'{col}_total_{suf}']=h+a
 new.append(r)
write('INCREMENTAL_20DEZ_55COL.csv',new);write('CONTROLE_INCLUSOES_REJEICOES.csv',inclusions)
inc=(P/'INCREMENTAL_20DEZ_55COL.csv').read_bytes().decode('utf-8-sig').splitlines(keepends=True)
(P/'BASE_EXPERIMENTAL_ATUALIZADA_55COL.csv').write_bytes(raw+(b'' if raw.endswith(b'\n') else b'\r\n')+''.join(inc[1:]).encode())
final=read(P/'BASE_EXPERIMENTAL_ATUALIZADA_55COL.csv');assert len(final)==6013 and len({r['id_fonte'] for r in final})==6013 and (P/'BASE_EXPERIMENTAL_ATUALIZADA_55COL.csv').read_bytes().startswith(raw)
audit=read(P/'MATRIZES_ORIGINAIS_RECUPERADAS_20DEZ.csv');mk={'Gols':'gols','Finalizações':'finalizacoes','Chutes no gol':'alvo','Escanteios':'escanteios'}
for r in audit:
 m=by[r['id_flashscore']];r['liga']=league(r['liga']);r['total_real']=sum(m[r['periodo']][mk[r['mercado']]]);r['classificacao_preliminar']='N/D_MAPA_INDIVIDUAL_NAO_RECUPERADO';r['cobertura_preliminar_referida']='FT_TODOS_E_GOLS_POR_TEMPO' if r['periodo']=='FT' or r['mercado']=='Gols' else 'PENDENCIA_ESTATISTICA_PRELIMINAR';r['resultado']='ABSTER' if not r['linha'] else ('ACERTO' if (r['total_real']>float(r['linha']) if r['direcao']=='Over' else r['total_real']<float(r['linha'])) else 'ERRO');r['fonte']=m['url'];r['consulta_utc']=m['consulta_utc'];r['classe']='ESTUDO_DOCUMENTAL_EXTRATOS_CHAT_TIMESTAMP_REFERIDO_NAO_HOMOLOGADO';r['aposta_executada']='NAO_COMPROVADA';r['distancia_real_linha']=r['total_real']-float(r['linha']) if r['linha'] else '';r['divergencia_encontrada']='Comparacao individual N/D; agregado preliminar sera confrontado separadamente'
 if r['linha']:r['linha']=float(r['linha']);r['frequencia']=int(r['frequencia'])

for r in audit:r['classificacao_revalidada']=r['resultado']
write('AUDITORIA_INDIVIDUAL_SINAIS_20DEZ.csv',audit)
old=read(OLD/'AUDITORIA_CONSOLIDADA_12_19_VERIFICADA.csv');prior=[]
for r in old:
 prior.append(dict(id_flashscore=r['id_flashscore'],decisao_id=r['decisao_id'],data=r['data_prevista'],liga=league(r['liga']),mercado=r['mercado'],periodo=r['periodo'],metodo=r['metodo'],linha=r['linha'],frequencia=r['frequencia'],direcao=r['direcao'],resultado=r['resultado']))
assert sum(r['resultado']=='ACERTO' for r in prior)==844 and sum(r['resultado']=='ERRO' for r in prior)==342
consolidated=prior+audit;write('AUDITORIA_CONSOLIDADA_12_20_SEM18.csv',consolidated)
def wilson(a,n):
 if not n:return(None,None)
 z=1.95996398454005;p=a/n;d=1+z*z/n;v=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n));return((p+z*z/(2*n)-v)/d,(p+z*z/(2*n)+v)/d)
rng=np.random.default_rng(20261220)
dims=[[],['metodo'],['liga'],['mercado'],['periodo'],['direcao'],['linha'],['frequencia'],['liga','mercado'],['liga','mercado','periodo'],['metodo','mercado','periodo'],['liga','direcao']]
def ranks(rows,co):
 out=[]
 for dim in dims:
  groups=collections.defaultdict(list)
  for r in rows:groups[tuple(str(r.get(k,'')) for k in dim)].append(r)
  for kk,rr in groups.items():
   c=collections.Counter(r['resultado'] for r in rr);a,e=c['ACERTO'],c['ERRO'];n=a+e;g=collections.defaultdict(lambda:[0,0])
   for r in rr:
    if r['resultado'] in ['ACERTO','ERRO']:g[r['id_flashscore']][0]+=r['resultado']=='ACERTO';g[r['id_flashscore']][1]+=1
   lo,hi=wilson(a,n);bl=bh=None
   if len(g)>=10:
    arr=np.array(list(g.values()));ix=rng.integers(0,len(arr),size=(5000,len(arr)));ss=arr[ix].sum(axis=1);bl,bh=map(float,np.quantile(ss[:,0]/ss[:,1],[.025,.975]))
   r=dict(coorte=co,dimensao=' × '.join(dim) or 'GERAL',grupo=' | '.join(kk) or 'TOTAL_INCLUI_ELITE',partidas=len(g),sinais_avaliados=n,acertos=a,erros=e,taxa_acerto=a/n if n else None,taxa_erro=e/n if n else None,ic95_inf=lo,ic95_sup=hi,ic95_cluster_inf=bl,ic95_cluster_sup=bh,ABSTER=c['ABSTER'],ND=c['N/D'],VOID=c['VOID'],pendencias=c['PENDENTE DOCUMENTAL'],adiamentos=c['ADIADO'],cobertura=n/len(rr),celulas=len(rr),bootstrap='5000 reamostragens por partida;>=10 jogos;exploratorio<30' if bl is not None else 'N/D <10 partidas',amostra_pequena=len(g)<30);r.update(zip(dim,kk));out.append(r)
 return out
rank=ranks(audit,'DOCUMENTAL_20DEZ')+ranks(prior,'DOCUMENTAL_12_19_SEM18')+ranks(consolidated,'DOCUMENTAL_12_20_SEM18');rank.sort(key=lambda r:(r['coorte'],r['dimensao'],-(r['taxa_acerto'] if r['taxa_acerto'] is not None else -1)));write('RANKING_IC95.csv',rank)
# Brighton: reconstruir somente atributos historicos, sem escolher linhas novas.
bright=[r for r in audit if r['id_flashscore']=='ERRNfIoB'];profiles=[];diagnostics=[]
for r in bright:
 if not r['linha']:continue
 col={'Gols':'gols','Finalizações':'finalizacoes','Chutes no gol':'chutes_no_alvo','Escanteios':'escanteios'}[r['mercado']]+'_total_'+{'FT':'jogo','1T':'1t','2T':'2t'}[r['periodo']];window=[]
 for team in ['Brighton','Ipswich']:
  prev=sorted([x for x in base if 'premier' in x['competicao'].lower() and x['data']<'2026-12-20' and norm(team) in [norm(x['mandante']),norm(x['visitante'])]],key=lambda x:(x['data'],x['id_fonte']),reverse=True)[:5];window+=prev
  for x in prev:profiles.append(dict(decisao_id=r['decisao_id'],equipe=team,id_historico=x['id_fonte'],data=x['data'],mandante=x['mandante'],visitante=x['visitante'],papel='MANDANTE' if norm(x['mandante'])==norm(team) else 'VISITANTE',mercado=r['mercado'],periodo=r['periodo'],total=float(x[col]),linha=r['linha'],direcao=r['direcao'],valor_equipe=float(x[col.replace('_total_','_mandante_' if norm(x['mandante'])==norm(team) else '_visitante_')]),valor_adversario=float(x[col.replace('_total_','_visitante_' if norm(x['mandante'])==norm(team) else '_mandante_')]),adversario=x['visitante'] if norm(x['mandante'])==norm(team) else x['mandante']))
 unique={x['id_fonte']:x for x in window};vals=[float(x[col]) for x in unique.values()];dd=r.copy();dd.update(media_reconstruida_snapshot5996=sum(vals)/len(vals) if vals else None,n_historicos=len(vals),frequencia_reconstruida=sum(v>r['linha'] if r['direcao']=='Over' else v<r['linha'] for v in vals),ids_historicos=';'.join(unique),defasagem_mais_recente=(datetime.date(2026,12,20)-max(datetime.date.fromisoformat(x['data']) for x in unique.values())).days if unique else None,vintage='Snapshot5996;versao original nao recuperada;nao equivale media original');diagnostics.append(dd)
write('DIAGNOSTICO_BRIGHTON_LINHAS.csv',diagnostics);write('JANELAS_BRIGHTON.csv',profiles)
pre=[r for r in audit if r['linha'] and r['cobertura_preliminar_referida']=='FT_TODOS_E_GOLS_POR_TEMPO'];pc=collections.Counter(r['resultado'] for r in pre);rest=[r for r in audit if r['linha'] and r['cobertura_preliminar_referida']=='PENDENCIA_ESTATISTICA_PRELIMINAR'];assert len(pre)==94 and len(rest)==92
summary={}
for key,rows in [('20DEZ',audit),('12_19_SEM18',prior),('12_20_SEM18',consolidated),('BRIGHTON',bright),('PRELIMINAR_COBERTURA_REVALIDADA',pre),('92_PENDENCIAS',rest)]:
 c=collections.Counter(r['resultado'] for r in rows);a,e=c['ACERTO'],c['ERRO'];summary[key]=dict(c,avaliados=a+e,taxa=a/(a+e) if a+e else None,ic95=wilson(a,a+e),por_metodo={met:dict(collections.Counter(r['resultado'] for r in rows if r['metodo']==met)) for met in ['LV4_CONVENCIONAL','ELITE']})
pend=[dict(tipo='MAPA_PRELIMINAR_INDIVIDUAL',quantidade=94,status='PENDENTE_DOCUMENTAL',impacto='Cobertura FT+gols recuperada;94 reavaliados;comparacao individual anterior nao possivel sem mapa original'),dict(tipo='MEDIAS_E_VERSAO_ORIGINAIS',quantidade=186,status='N/D_DOCUMENTAL',impacto='Linhas,lados,frequencias e estrelas recuperados;medias e hash/base exatos nao recuperados;nao substituidos pelo snapshot atual'),dict(tipo='UNIVERSO_19_VS17',quantidade=2,status='NAO_IDENTIFICADO_NAO_INVENTADO',impacto='17confrontos nominais recuperados e verificados;menção19 sem dois nomes nao amplia universo'),dict(tipo='PENDENCIAS_ESTATISTICAS',quantidade=92,status='RESOLVIDAS',impacto='408valoresdiretos;34finalizacoes33alvo25escanteios recuperados'),dict(tipo='SUNDERLAND_METODO',quantidade=2,status='RESOLVIDA_POR_EXTRATO_ORIGINAL',impacto='O1.5FTgols convencional70%;U2.5gols2T Elite90%;ambos ACERTO'),dict(tipo='HERDADAS_18_19',quantidade=23,status='SEGREGADAS',impacto='23sinais sauditas adiados,1ABSTERadiado;18/12 sem linhas e simulacao17 excluidos;nao reabertos nesta missao')]
write('CONTROLE_PENDENCIAS_E_DIVERGENCIAS.csv',pend)
results=dict(status='LIQUIDACAO_20_COMPLETA_DOCUMENTAL_CONDICIONADA;CONCILIACAO_PRELIMINAR_INDIVIDUAL_PARCIAL',universo_confirmado=17,mencao19_nao_identificados=2,matrizes_celulas=204,sinais=186,elite=116,abster=18,valores_diretos=408,derivados=0,pendencias_estatisticas_resolvidas=92,pendencias_estatisticas_restantes=0,base_inicial=5996,incorporadas=len(new),rejeitadas=sum(r['status']!='INCLUIDA_COMPLETA' for r in inclusions),base_final=len(final),base_original_sha256=hashlib.sha256(raw).hexdigest(),base_final_sha256=hashlib.sha256((P/'BASE_EXPERIMENTAL_ATUALIZADA_55COL.csv').read_bytes()).hexdigest(),mapa_preliminar_individual_recuperado=False,medias_e_versao_originais_recuperadas=False,exportacao_nativa_chat=False,modelos_alterados=False,recencia_bloqueada=True,resumo=summary)
(P/'RESULTADOS.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
(P/'workbook_data.json').write_text(json.dumps(dict(rankings=rank,audit=audit,brighton=diagnostics,profiles=profiles,pendencias=pend,summary=results),ensure_ascii=False))
for cp,desc in [('CP03','186sinais liquidados;Sunderland resolvido;Brighton auditado;mapa preliminar ausente'),('CP04','5996+17=6013;55colunas;prefixo anterior preservado'),('CP05','RankingsWilson+bootstrappartida5000;coortes separadas;sem promocao')]:
 (P/f'CHECKPOINT_{cp}.json').write_text(json.dumps(dict(etapa=desc,status=results['status'],resumo=results),ensure_ascii=False,indent=2))
print(json.dumps(results,ensure_ascii=False,indent=2))
