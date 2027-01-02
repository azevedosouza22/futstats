from pathlib import Path
import csv,json,re,hashlib,unicodedata,collections,math
import numpy as np
P=Path(__file__).parent
B=Path('/workspace/scratch/41b66faaf8c7')
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def write(name,rows):
 if not rows:return
 keys=list(dict.fromkeys(k for r in rows for k in r))
 with (P/name).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,keys);w.writeheader();w.writerows(rows)
def norm(s):return ''.join(c for c in unicodedata.normalize('NFKD',s.lower()) if c.isalnum())
def wilson(a,n):
 if not n:return (None,None)
 z=1.95996398454005;p=a/n;d=1+z*z/n;v=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n));return((p+z*z/(2*n)-v)/d,(p+z*z/(2*n)+v)/d)
basepath=B/'recuperacao1617/out/BASE_EXPERIMENTAL_F360_1617DEZ_5966_55COL.csv'
base=read(basepath);headers=list(base[0]);assert len(base)==5966 and len(headers)==55
matches=[json.loads(f.read_text()) for f in sorted((P/'coletas').glob('*.json'))]
assert len(matches)==30 and len({m['id'] for m in matches})==30
for m in matches:
 for k in ['gols','finalizacoes','alvo','escanteios']:
  for t in range(2):assert m['FT'][k][t]==m['1T'][k][t]+m['2T'][k][t]
 for per in ['FT','1T','2T']:
  for k in ['gols','finalizacoes','alvo','escanteios']:assert len(m[per][k])==2 and all(isinstance(v,int) and v>=0 for v in m[per][k])
  assert all(m[per]['alvo'][t]<=m[per]['finalizacoes'][t] for t in range(2))
new=[];rejected=[];ids={r['id_fonte'] for r in base};comps={(r['data'],norm(r['mandante']),norm(r['visitante'])) for r in base}
for m in sorted(matches,key=lambda m:(m['data'],m['id'])):
 if m['id'] in ids or (m['data'],norm(m['mandante']),norm(m['visitante'])) in comps:rejected.append(m['id']);continue
 r={k:'' for k in headers};r.update(id_fonte=m['id'],tipo_amostra='BASE_EXPERIMENTAL_F360_PESQUISA',equipe_amostra='N/D',competicao=m['competicao'],data=m['data'],data_titulo_fonte=m['data'],hora_exibida_fonte=m.get('hora',''),fuso_horario_fonte='America/Sao_Paulo',divergencia_data='nao',mandante=m['mandante'],visitante=m['visitante'],fonte=m['fonte'],url_fonte=m['url'],sofascore_status='NAO_NECESSARIO',observacoes='24 valores diretos Flashscore; FT90; sem prorrogacao ou penaltis; consulta '+m.get('consulta_utc','2026-12-20T00:08/00:12Z intervalo documentado')+'; sem promocao para producao; bloqueio recencia mantido')
 for per,suffix in [('FT','jogo'),('1T','1t'),('2T','2t')]:
  for mk,col in [('gols','gols'),('finalizacoes','finalizacoes'),('alvo','chutes_no_alvo'),('escanteios','escanteios')]:
   h,a=m[per][mk];r[f'{col}_mandante_{suffix}']=h;r[f'{col}_visitante_{suffix}']=a;r[f'{col}_total_{suffix}']=h+a
 # URLs por periodo nao sintetizadas: a URL de identidade e os 3 periodos lidos constam da coleta.
 new.append(r);ids.add(m['id']);comps.add((m['data'],norm(m['mandante']),norm(m['visitante'])))
write('INCREMENTAL_18_19DEZ_55COL.csv',new)
write('INCREMENTAL_18DEZ_55COL.csv',[r for r in new if r['data']=='2026-12-18'])
write('INCREMENTAL_19DEZ_55COL.csv',[r for r in new if r['data']=='2026-12-19'])
# Preservacao integral byte a byte do prefixo original.
raw=basepath.read_bytes();inc=(P/'INCREMENTAL_18_19DEZ_55COL.csv').read_bytes().decode('utf-8-sig').splitlines(keepends=True)
(P/'BASE_EXPERIMENTAL_ATUALIZADA_55COL.csv').write_bytes(raw+('' if raw.endswith(b'\n') else '\r\n').encode()+''.join(inc[1:]).encode('utf-8'))
assert (P/'BASE_EXPERIMENTAL_ATUALIZADA_55COL.csv').read_bytes().startswith(raw)
assert len(read(P/'BASE_EXPERIMENTAL_ATUALIZADA_55COL.csv'))==5966+len(new)
text=(P/'fontes/ESTUDO_19_ORIGINAL.md').read_text();sections=re.split(r'\n## ',text)[1:];assert len(sections)==27
leagues=['Premier League']*5+['La Liga']*4+['Bundesliga']*5+['Serie A Italia']*3+['Eredivisie']*3+['Super Lig Turquia']*3+['Liga Portugal']*2+['Saudi Pro League']*2
markets={'Gols':'gols','Finalizações':'finalizacoes','Chutes no gol':'alvo','Escanteios':'escanteios'}
ms19=[m for m in matches if m['data']=='2026-12-19'];audit=[];frozen=[];post=[]
# A ordem do estudo e preservada; correspondencia por nomes e aliases de identidade.
alias={'hull':'hullcity','alkmaar':'azalkmaar','sittard':'fortunasittard','alverca':'fcalverca','casa pia':'casapia','racing':'racingsantander','racing santander':'racingsantander','barcelona':'barcelona','manchester city':'manchestercity','bayern':'bayernmunich'}
def n(s):return norm(alias.get(s.lower(),s))
for idx,sec in enumerate(sections):
 head=sec.splitlines()[0];hour,pair=head.split(' BRT — ',1);home,away=pair.split(' x ');last=re.search(r'Últimos registros: (\d{4}-\d\d-\d\d) / (\d{4}-\d\d-\d\d)',sec)
 cand=[m for m in ms19 if (n(home)==n(m['mandante']) or n(home) in n(m['mandante']) or n(m['mandante']) in n(home)) and (n(away)==n(m['visitante']) or n(away) in n(m['visitante']) or n(m['visitante']) in n(away))]
 if idx<25:
  if len(cand)!=1:raise ValueError((idx,home,away,[(m['mandante'],m['visitante']) for m in cand]))
  m=cand[0]
 else:m=None
 for line in sec.splitlines():
  if not line.startswith('|'):continue
  parts=[x.strip() for x in line.strip('|').split('|')]
  if parts[0] not in markets:continue
  market=parts[0]
  for per,cell in zip(['FT','1T','2T'],parts[1:]):
   r=dict(decisao_id=f'F360-19DEC-{idx+1:02d}-{per}-{markets[market]}',data_prevista='2026-12-19',hora_original_brt=hour,mandante=home,visitante=away,liga=leagues[idx],mercado=market,periodo=per,texto_congelado=cell,metodo='ELITE' if 'ELITE' in cell else 'LV4_CONVENCIONAL',direcao='',linha='',frequencia='',media_historica='',ultima_hist_mandante=last[1] if last else '',ultima_hist_visitante=last[2] if last else '',id_flashscore=m['id'] if m else 'N/D',total_real='',resultado='',fonte=m['url'] if m else 'https://www.saff.com.sa/Championships/live-361',classe_temporal='DOCUMENTAL_PREJOGO_GIT_DATADO_NAO_HOMOLOGADO',aposta_comprovada='NAO_LOCALIZADA',preliminar_individual='N/D_MAPA_ORIGINAL_NAO_RECUPERADO')
   if cell!='ABSTER':
    z=re.search(r'O([\d.]+) (\d+)/10 média ([\d.]+)',cell);assert z,cell
    r.update(direcao='Over',linha=float(z[1]),frequencia=int(z[2]),media_historica=float(z[3]))
   frozen.append(r.copy())
   if m:r['total_real']=sum(m[per][markets[market]])
   if cell=='ABSTER':r['resultado']='ABSTER'
   elif not m:r['resultado']='ADIADO'
   else:r['resultado']='ACERTO' if r['total_real']>r['linha'] else 'ERRO'
   if isinstance(r['linha'],float) and m:r['distancia_real_linha']=r['total_real']-r['linha'];r['desvio_real_media']=r['total_real']-r['media_historica']
   audit.append(r)
 if not m:post.append(dict(data_original='2026-12-19',hora_original_brt=hour,mandante=home,visitante=away,nova_data='2026-12-21',situacao='ADIADO; NAO VOID; FORA DENOMINADOR 19DEZ',sinais=11 if idx==25 else 12,elite=2,fonte='https://www.saff.com.sa/Championships/live-361',verificacao='Agenda oficial indexada atual e paginas oficiais de clubes; navegador atual mostrou No fixtures in this round',divergencia='Calendario legado ainda 19/12; horario Al Ittihad atual20:00 vs legado20:30 Arabia; nao homologar horario sem nova consulta'))
assert len(audit)==324 and sum(r['resultado']=='ADIADO' for r in audit)==23
write('PREVISOES_19_CONGELADAS.csv',frozen);write('CONTROLE_JOGOS_ADIADOS.csv',post)
for m in matches:
 if m['data']!='2026-12-18':continue
 for market,mk in markets.items():
  for per in ['FT','1T','2T']:
   audit.append(dict(decisao_id=f"F360-18DEC-{m['id']}-{per}-{mk}",data_prevista='2026-12-18',mandante=m['mandante'],visitante=m['visitante'],liga=m['competicao'],mercado=market,periodo=per,id_flashscore=m['id'],total_real=sum(m[per][mk]),resultado='N/D',metodo='NAO_IDENTIFICADO',classe_temporal='AGENDA_RECUPERADA_SEM_MATRIZ_ORIGINAL',fonte=m['url'],motivo='Linhas e classificacao por celula nao recuperadas; agregado documental45sinais/15ABSTER nao alocado'))
write('AUDITORIA_INDIVIDUAL_SINAIS.csv',audit)
old=read(B/'recuperacao1617/out/AUDITORIA_CONSOLIDADA_12_17.csv');docs=[]
for r in old:
 if r['resultado'] not in ['ACERTO','ERRO','ABSTER','N/D','VOID']:continue
 if r.get('excluir_ranking_prejogo') in ['SIM','true','True','1']:continue
 docs.append(dict(decisao_id=r['decisao_id'],data_prevista=r['data_prevista'],id_flashscore=r['jogo_id_flashscore'],liga='',mercado=r['mercado'],periodo=r['periodo'],metodo='ELITE' if r['elite_original']=='SIM' else 'LV4_CONVENCIONAL',resultado=r['resultado'],linha=r['linha'],frequencia=r['ocorrencias'],direcao=r['direcao']))
baseby={r['id_fonte']:r for r in base}
for r in docs:r['liga']=baseby.get(r['id_flashscore'],{}).get('competicao','N/D')
assert sum(r['resultado']=='ACERTO' for r in docs)==651 and sum(r['resultado']=='ERRO' for r in docs)==268
all19=audit[:324];consolidated=docs+all19
write('AUDITORIA_CONSOLIDADA_12_19_VERIFICADA.csv',consolidated)
dims=[[],['metodo'],['liga'],['mercado'],['periodo'],['linha'],['frequencia'],['direcao'],['liga','mercado'],['liga','mercado','periodo'],['metodo','liga','mercado']]
rng=np.random.default_rng(20261219)
def ranks(rows,cohort):
 out=[]
 for dim in dims:
  groups=collections.defaultdict(list)
  for r in rows:groups[tuple(str(r.get(k,'')) for k in dim)].append(r)
  for key,rr in groups.items():
   c=collections.Counter(r['resultado'] for r in rr);a,e=c['ACERTO'],c['ERRO'];nn=a+e;ev=[r for r in rr if r['resultado'] in ['ACERTO','ERRO']];games=collections.defaultdict(lambda:[0,0])
   for r in ev:games[r['id_flashscore']][0]+=r['resultado']=='ACERTO';games[r['id_flashscore']][1]+=1
   lo,hi=wilson(a,nn);bl=bh=None
   if len(games)>=20:
    arr=np.array(list(games.values()));ix=rng.integers(0,len(arr),size=(5000,len(arr)));s=arr[ix].sum(axis=1);boot=s[:,0]/s[:,1];bl,bh=map(float,np.quantile(boot,[.025,.975]))
   d=dict(coorte=cohort,dimensao=' × '.join(dim) or 'GERAL',grupo=' | '.join(key) or 'TOTAL_INCLUI_ELITE',partidas=len(games),sinais_avaliados=nn,acertos=a,erros=e,taxa_acerto=a/nn if nn else None,taxa_erro=e/nn if nn else None,ic95_inf=lo,ic95_sup=hi,ic95_cluster_inf=bl,ic95_cluster_sup=bh,bootstrap='5000 reamostragens por partida; cautela <30 jogos' if bl is not None else 'N/D <20 partidas',ABSTER=c['ABSTER'],ND=c['N/D'],VOID=c['VOID'],pendencias=c['PENDENTE'],adiamentos=c['ADIADO'],cobertura=nn/len(rr),celulas=len(rr),amostra_pequena=len(games)<30)
   d.update(zip(dim,key));out.append(d)
 return out
rank=ranks(all19,'DOCUMENTAL_19DEZ')+ranks(consolidated,'DOCUMENTAL_12_17_MAIS_19_SEM_18')
rank.sort(key=lambda r:(r['coorte'],r['dimensao'],-(r['taxa_acerto'] if r['taxa_acerto'] is not None else -1)));write('RANKING_IC95.csv',rank)
pend=[dict(tipo='PREVISAO_ORIGINAL_18DEZ',partidas=5,quantidade=60,unidade='celulas sem linhas',impacto='18/12 nao pode ser fechado;45sinais e15ABSTER agregados nao alocados',status='PENDENTE_DOCUMENTAL'),dict(tipo='MAPA_PRELIMINAR_19DEZ',partidas=25,quantidade=127,unidade='classificacoes individuais',impacto='267 sinais liquidados diretamente; impossivel confrontar individualmente as127 classificacoes preliminares',status='PENDENTE_DOCUMENTAL'),dict(tipo='ADIAMENTOS_19DEZ',partidas=2,quantidade=23,unidade='sinais',impacto='Separados; nova data21/12; nao entram acertos/erros',status='AGUARDAR_REALIZACAO'),dict(tipo='SAFF_CALENDARIO',partidas=2,quantidade=1,unidade='divergencia versoes',impacto='Atual indexado21/12; legado19/12; horario Ittihad20:00/20:30 divergente; UI sem fixtures',status='DIVERGENCIA_REGISTRADA')]
write('CONTROLE_PENDENCIAS_E_DIVERGENCIAS.csv',pend)
# Diagnostico turco com as linhas congeladas e janelas disponiveis, sem gerar sinais novos.
turk=[r for r in all19 if r['liga']=='Super Lig Turquia'];histdetails=[];profiles=[]
for r in turk:
 if r['linha']=='':continue
 col={'Gols':'gols','Finalizações':'finalizacoes','Chutes no gol':'chutes_no_alvo','Escanteios':'escanteios'}[r['mercado']]+'_total_'+{'FT':'jogo','1T':'1t','2T':'2t'}[r['periodo']]
 windows=[]
 for team in [r['mandante'],r['visitante']]:
  prev=sorted([x for x in base if 'tur' in x['competicao'].lower() and x['data']<'2026-12-19' and n(team) in [n(x['mandante']),n(x['visitante'])]],key=lambda x:x['data'],reverse=True)[:5]
  windows+=prev
  for x in prev:profiles.append(dict(decisao_id=r['decisao_id'],equipe=team,id_historico=x['id_fonte'],data=x['data'],mandante=x['mandante'],visitante=x['visitante'],papel='MANDANTE' if n(x['mandante'])==n(team) else 'VISITANTE',mercado=r['mercado'],periodo=r['periodo'],total=float(x[col]),linha_congelada=r['linha'],acerto_na_linha=float(x[col])>r['linha'],valor_equipe=float(x[col.replace('_total_','_mandante_' if n(x['mandante'])==n(team) else '_visitante_')]),valor_adversario=float(x[col.replace('_total_','_visitante_' if n(x['mandante'])==n(team) else '_mandante_')]),adversario=x['visitante'] if n(x['mandante'])==n(team) else x['mandante']))
 unique={x['id_fonte']:x for x in windows};vals=[float(x[col]) for x in unique.values()];d=r.copy();d.update(n_historicos_reconstruidos=len(vals),media_reconstruida=sum(vals)/len(vals) if vals else None,frequencia_reconstruida=sum(v>r['linha'] for v in vals),ids_historicos=';'.join(unique),vintage='Snapshot5966; disponibilidade original nao autenticada');d['dias_defasagem_mandante']=(__import__('datetime').date(2026,12,19)-__import__('datetime').date.fromisoformat(r['ultima_hist_mandante'])).days;d['dias_defasagem_visitante']=(__import__('datetime').date(2026,12,19)-__import__('datetime').date.fromisoformat(r['ultima_hist_visitante'])).days;histdetails.append(d)
write('DIAGNOSTICO_TURQUIA_LINHAS.csv',histdetails);write('JANELAS_TURQUIA.csv',profiles)
summ={}
for label,rows in [('19DEZ',all19),('12_17',docs),('12_17_MAIS_19_SEM_18',consolidated),('TURQUIA_19',turk)]:
 c=collections.Counter(r['resultado'] for r in rows);a,e=c['ACERTO'],c['ERRO'];summ[label]=dict(c,avaliados=a+e,taxa=a/(a+e),ic95=wilson(a,a+e),por_metodo={met:dict(collections.Counter(r['resultado'] for r in rows if r['metodo']==met)) for met in ['LV4_CONVENCIONAL','ELITE']})
results=dict(status='PARCIAL_DOCUMENTAL_18_E_RECONCILIACAO_PRELIMINAR_19',base_inicial=5966,incorporadas=len(new),rejeitadas=rejected,base_final=5966+len(new),partidas_18=5,partidas_19=25,valores_diretos=720,derivados=0,pendencias_estatisticas_19_resolvidas=140,preliminares_individuais_sem_mapa=127,estatisticas_18_completas=True,previsoes_18_recuperadas=False,adiados=23,modelos_alterados=False,recencia_bloqueada=True,base_original_sha256=hashlib.sha256(raw).hexdigest(),resumo=summ)
(P/'RESULTADOS.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
(P/'workbook_data.json').write_text(json.dumps(dict(rankings=rank,audit=audit,turkey=histdetails,profiles=profiles,pendencias=pend,postponed=post,summary=results),ensure_ascii=False))
print(json.dumps(results,ensure_ascii=False,indent=2))
