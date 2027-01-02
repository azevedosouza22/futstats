import pathlib,csv,json,hashlib,datetime,math,collections,re,io
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=pathlib.Path(__file__).parent;S=P/'source';O=P/'out'
def rd(p):return list(csv.DictReader(open(p,encoding='utf-8-sig')))
def wr(n,rows,fields=None):
 with open(O/n,'w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=fields or list(rows[0]));w.writeheader();w.writerows(rows)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
a=rd(O/'AUDITORIA_INDIVIDUAL.csv');frozen=rd(S/'DECISOES_408_CONGELADAS.csv');raw=json.load(open(O/'LOTE_01.json'));inc=rd(O/'BASE_INCREMENTAL_55COL.csv');old=rd(S/'BASE_ORIGEM_5959_55COL.csv');b=rd(O/'BASE_EXPERIMENTAL_F360_15DEZ_5961_55COL.csv')
assert b[:5959]==old and len(b)==5961 and len(inc)==2
assert len({x['id_fonte'] for x in b})==5961 and all(len(x)==55 for x in b)
assert len(a)==24 and all(all(x[k]==y[k] for k in y) for x,y in zip(a,frozen))
for x in a:
 x['era_pendencia_declarada']='SIM' if x['mandante_original']=='Al Ahli' and x['periodo']=='2T' and x['mercado'] in ['Finalizações','Chutes no gol'] else 'NAO'
 x['preliminar_individual_original']='N/D' # Only aggregate and two pending cells were supplied.
 x['margem_media_linha']=round(float(x['media'])-float(x['linha']),4) if x['linha']!='N/D' else ''
 x['distancia_real_linha']=round(float(x['total_real'])-float(x['linha']),4) if x['linha']!='N/D' else ''
wr('AUDITORIA_INDIVIDUAL.csv',a)
prev=json.load(open(S/'AUDITORIAS_ANTERIORES.json'));past=[]
for n,s in prev.items():
 (S/n).write_bytes(s.encode('utf-8'));past+=list(csv.DictReader(io.StringIO(s.lstrip('\ufeff'))))
assert len(past)==960 and collections.Counter(x['resultado'] for x in past)=={'ACERTO':607,'ERRO':252,'ABSTER':101}
allrows=past+a
assert len({x['decisao_id'] for x in allrows})==984 and len(set(x['jogo_key'] for x in allrows))==82
assert sum(x['resultado'] in ['ACERTO','ERRO'] for x in allrows)==882
fields=list(dict.fromkeys(k for x in allrows for k in x));wr('AUDITORIA_CONSOLIDADA_12_15.csv',allrows,fields)
keys=list(dict.fromkeys(x['jogo_key'] for x in allrows));ki={k:i for i,k in enumerate(keys)};rng=np.random.default_rng(12152026);B=5000;W=np.zeros((B,len(keys)),dtype=int)
for d in ['12DEC','13DEC','14DEC','15DEC']:
 inds=[i for i,k in enumerate(keys) if d in k];draw=rng.choice(inds,size=(B,len(inds)),replace=True)
 for j in range(len(inds)):np.add.at(W,(np.arange(B),draw[:,j]),1)
def stat(rows):
 c=collections.Counter(x['resultado'] for x in rows);h,e=c['ACERTO'],c['ERRO'];n=h+e;k=len(set(x['jogo_key'] for x in rows if x['resultado'] in ['ACERTO','ERRO']))
 r=dict(acertos=h,erros=e,n=n,jogos=k,nd=c['N_D'],abster=c['ABSTER'],void=c['VOID'],taxa_pct='',ic95_wilson_inf='',ic95_wilson_sup='',ic95_cluster_inf='',ic95_cluster_sup='',cluster_metodo='N/D_MENOS_DE10_PARTIDAS')
 if not n:return r
 p=h/n;z=1.959963984540054;den=1+z*z/n;cen=(p+z*z/(2*n))/den;delta=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den;r.update(taxa_pct=round(p*100,4),ic95_wilson_inf=round((cen-delta)*100,4),ic95_wilson_sup=round((cen+delta)*100,4))
 if k>=10:
  hs=np.zeros(len(keys));ns=hs.copy()
  for x in rows:
   if x['resultado'] in ['ACERTO','ERRO']:i=ki[x['jogo_key']];ns[i]+=1;hs[i]+=x['resultado']=='ACERTO'
  dn=W@ns;pn=W@hs;q=np.nanquantile(np.divide(pn,dn,out=np.full(B,np.nan),where=dn>0),[.025,.975])
  r.update(ic95_cluster_inf=round(q[0]*100,4),ic95_cluster_sup=round(q[1]*100,4),cluster_metodo='BOOTSTRAP_PARTIDA_ESTRATIFICADO_DIA_B5000_SEED12152026')
 return r
scopes=['LV4_TOTAL','LV4_CONVENCIONAL','ELITE']
def subset(rows,scope):return rows if scope=='LV4_TOTAL' else [x for x in rows if (x['elite_original']=='SIM')==(scope=='ELITE')]
rank=[]
for day in ['2026-12-12','2026-12-13','2026-12-14','2026-12-15','CONSOLIDADO_12_15']:
 rows=allrows if day=='CONSOLIDADO_12_15' else [x for x in allrows if x['data_prevista']==day]
 for scope in scopes:
  rr=subset(rows,scope);groups=[('GERAL','TODOS',rr)]
  for col,dim,vals in [('mercado','MERCADO',['Gols','Finalizações','Chutes no gol','Escanteios']),('periodo','PERIODO',['FT','1T','2T']),('direcao','DIRECAO',['Over','Under'])]:
   groups += [(dim,v,[x for x in rr if x[col]==v]) for v in vals]
  groups += [('FREQUENCIA',v,[x for x in rr if x['ocorrencias']+'/'+x['amostra']==v]) for v in ['7/10','8/10','9/10','10/10','7/9','8/9']]
  groups += [('MERCADO_PERIODO',m+' / '+p,[x for x in rr if x['mercado']==m and x['periodo']==p]) for m in ['Gols','Finalizações','Chutes no gol','Escanteios'] for p in ['FT','1T','2T']]
  for dim,label,ss in groups:rank.append(dict(data=day,metodo=scope,dimensao=dim,grupo=label,**stat(ss)))
rank.sort(key=lambda r:(r['data'],r['metodo'],r['dimensao'],-float(r['taxa_pct'] or -1),-r['n'],r['grupo']));wr('RANKING_IC95.csv',rank)
def chart(day,name):
 fig,axs=plt.subplots(2,2,figsize=(17,11))
 for ax,dim,title in zip(axs.flat,['GERAL','MERCADO','PERIODO','FREQUENCIA'],['Métodos (Elite é subconjunto do total)','Mercados','Períodos','Frequência histórica']):
  rs=[x.copy() for x in rank if x['data']==day and x['dimensao']==dim and x['n'] and (dim=='GERAL' or x['metodo']=='LV4_TOTAL')]
  if dim=='GERAL':
   for x in rs:x['grupo']={'LV4_TOTAL':'Total (inclui Elite)','ELITE':'Elite','LV4_CONVENCIONAL':'LV4 convencional'}[x['metodo']]
  rs.sort(key=lambda r:-r['taxa_pct'])
  for i,r in enumerate(rs):
   p=r['taxa_pct'];ax.barh(i,p,height=.65,color='#239b65');ax.barh(i,100-p,left=p,height=.65,color='#d85858');ax.errorbar(p,i,xerr=[[p-r['ic95_wilson_inf']],[r['ic95_wilson_sup']-p]],fmt='o',color='#172c3b',capsize=4)
  ax.set_yticks(range(len(rs)),[f"{r['grupo']}\n{r['taxa_pct']:.1f}% · {r['acertos']}A/{r['erros']}E · n={r['n']}" for r in rs],fontsize=10);ax.invert_yaxis();ax.set_xlim(0,100);ax.axvline(50,ls='--',color='#222');ax.set_title(title,weight='bold');ax.set_xlabel('Percentual · intervalo: Wilson 95%');ax.spines[['top','right']].set_visible(False)
 fig.suptitle('F360 · '+day+'\nVerde: acertos · vermelho: erros · fechamento documental',fontsize=18,weight='bold')
 fig.text(.02,.015,'Referência de 50% sem significado de lucro/break-even. Sinais da mesma partida são dependentes.\n15/12 tem apenas 2 jogos e 2 sinais Elite; não demonstra superioridade. Bloqueio de recência mantido.',fontsize=10)
 fig.tight_layout(rect=[0,.07,1,.92]);fig.savefig(O/name,dpi=160);plt.close(fig)
chart('2026-12-15','RANKING_IC95.png');chart('CONSOLIDADO_12_15','RANKING_CONSOLIDADO_12_15.png')
summary={d:{s:stat(subset(allrows if d=='CONSOLIDADO_12_15' else [x for x in allrows if x['data_prevista']==d],s)) for s in scopes} for d in ['2026-12-12','2026-12-13','2026-12-14','2026-12-15','CONSOLIDADO_12_15']}
div=[{'id':'zwxPvoN7','tipo':'FINALIZACOES','flashscore':{'FT':[5,16],'1T':[3,6],'2T':[2,10]},'fotmob_FT':[5,16],'status':'RESOLVIDA_PARA_FECHAMENTO:21FT=9_1T+12_2T;alternativa_provisoria_nao_fornecida','fonte_complementar':'https://www.fotmob.com/es-419/matches/al-hazem-vs-al-qadsiah/9jk10q4'},{'id':'OGqwlk0L','tipo':'HORARIO','prejogo_BRT':'14:30','flashscore_BRT':'14:00','fotmob_UTC':'17:00','status':'DIFERENCA_DE_AGENDA_REGISTRADA;ORIGINAL_NAO_ALTERADO;MESMA_IDENTIDADE_DATA','fonte_complementar':'https://www.fotmob.com/matches/al-ahli-vs-al-ettifaq/2i7fg11'}]
(O/'DIVERGENCIAS.json').write_text(json.dumps(div,ensure_ascii=False,indent=2))
# Pure chronological replay, preserving forecasts. Source sample used 5913, never 5959 new results.
study=(S/'PREJOGO_ESTUDOS__F360-ESTUDO-20261215-5913-RECENCIA.md').read_text();idmap={r['id_fonte']:r for r in old};replay=[]
mm={'Gols':'gols','Finalizações':'finalizacoes','Chutes no gol':'chutes_no_alvo','Escanteios':'escanteios'};pm={'FT':'jogo','1T':'1t','2T':'2t'}
for n,block in enumerate(re.split(r'(?m)^## ',study)[1:],1):
 ids=re.findall(r'([A-Za-z0-9]{8}):(2026-\d\d-\d\d)',block);assert len(ids)==10 and all(i in idmap for i,d in ids)
 for x in [x for x in a if x['jogo_key']==f'F360-15DEC-{n:02}']:
  if x['linha']=='N/D':continue
  vals=[int(idmap[i][mm[x['mercado']]+'_total_'+pm[x['periodo']]]) for i,d in ids];mean=sum(vals)/10;freq=sum(v>float(x['linha']) for v in vals)
  assert round(mean,1)==float(x['media']) and freq==int(x['ocorrencias']) and all(d<'2026-12-15' for i,d in ids)
  replay.append(dict(decisao_id=x['decisao_id'],n=10,ids=';'.join(i for i,d in ids),media=mean,frequencia=freq,ultima_data=max(d for i,d in ids),primeira_data=min(d for i,d in ids),sem_dados_futuros=True,conferido=True))
wr('REPLAY_AMOSTRAS.csv',replay)
result={'status':'FINAL_DOCUMENTAL_BLOQUEADO_RECENCIA','day':'2026-12-15','games':2,'cells':24,'signals':23,'hits':20,'errors':3,'abster':1,'nd':0,'void':0,'elite_hits':2,'elite_errors':0,'direct_values':48,'derived_values':0,'before':5959,'after':5961,'new':2,'ids':[r['id'] for r in raw],'summaries':summary,'preliminary_user':{'hits':18,'errors':3,'pending':2,'abster':1},'preliminary_cell_map_found':False,'pending_cells_resolved':['AlAhli_Finalizacoes_2T','AlAhli_SOT_2T'],'divergences':div,'native_ts':False,'models_changed':False,'roi':None,'merge':False,'deploy':False}
(O/'RESULTADOS.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
def table(rows):
 return '|Grupo|🟢|🔴|n|Taxa|IC95% Wilson|ABSTER|N/D|VOID|\n|---|---:|---:|---:|---:|---|---:|---:|---:|\n'+'\n'.join(f"|{label}|{r['acertos']}|{r['erros']}|{r['n']}|{r['taxa_pct']}%|{r['ic95_wilson_inf']}–{r['ic95_wilson_sup']}%|{r['abster']}|{r['nd']}|{r['void']}|" for label,r in rows)+'\n'
for day,name in [('2026-12-15','RELATORIO_FINAL_20261215.md'),('CONSOLIDADO_12_15','RELATORIO_CONSOLIDADO_12_15_DEZ.md')]:
 ss=summary[day]
 rep=['# F360 — '+day+' — fechamento definitivo documental','',table([(s,ss[s]) for s in scopes]),
 'O total inclui Elite; convencional exclui Elite. ABSTER fica fora do denominador. Todas as previsões e linhas originais foram preservadas. Zero SELECIONAR no estudo de 15/12; nenhum sinal equivale a aposta comprovada.',
 '','## Evolução diária','',table([(d,summary[d]['LV4_TOTAL']) for d in summary if d!='CONSOLIDADO_12_15']),
 'Consolidado: 82 jogos, 984 indicadores, 882 sinais (102 Elite), 627 acertos, 255 erros e 102 ABSTER. Os fechamentos de 12/12 e 13–14/12 foram recuperados da branch e reaproveitados, sem recoleta ou alteração.',
 '','## Mercados, períodos, frequências e cruzamentos','']
 for met in scopes:
  rep += ['### '+met,'']
  for dim in ['MERCADO','PERIODO','FREQUENCIA','MERCADO_PERIODO','DIRECAO']:
   rep += ['**'+dim+'**','',table([(r['grupo'],r) for r in rank if r['data']==day and r['metodo']==met and r['dimensao']==dim])]
 rep += ['Under e grupos sem amostra: taxa e IC N/D, sem inferir desempenho. Denominadores 7/9 e 8/9 de Fredrikstad × Molde permanecem separados; não foram convertidos em /10.',
 '','## Os 48 valores de 15/12','',
 '|Jogo / período|Gols M–V|Finalizações M–V|No alvo M–V|Escanteios M–V|','|---|---:|---:|---:|---:|']
 for j in raw:
  for per,v in zip(['FT','1T','2T'],j['values']):rep.append('|'+j['home']+' × '+j['away']+' / '+per+'|'+'|'.join(f'{v[i]}–{v[i+1]}' for i in range(0,8,2))+'|')
 rep += ['','## Recuperação e divergências','',
 'Al Ahli × Al Ettifaq: 2T teve 15–3 finalizações e 6–0 no alvo; Over11,5 e Over4,5 acertaram. Escanteios FT7–1, 1T4–0 e 2T3–1, todos lidos diretamente. Al Hazem × Al-Qadsiah: FT5–16 finalizações, 1T3–6 e 2T2–10, total21=9+12. FotMob confirma FT5–16, concordando com Flashscore. A versão numérica divergente do preliminar não foi disponibilizada; não foi inventada para compor uma comparação.',
 'Flashscore exibe Al Ahli às14h BRT; estudo original registrou14h30, citando calendário SAFF. FotMob exibe17hUTC (=14hBRT), concordando com Flashscore. A diferença de agenda fica registrada sem corrigir retrospectivamente o estudo. A data real é15/12/2026 nas duas partidas. Nenhuma prorrogação ou disputa de pênaltis; pênalti durante o tempo regulamentar é gol regular, incluído.',
 'Flashscore IDs e URLs: https://www.flashscore.com.br/jogo/futebol/al-hazm-YZFeqj3D/al-qadsiah-tvQZtrTd/?mid=zwxPvoN7 e https://www.flashscore.com.br/jogo/futebol/al-ahli-sc-0MHmoCY0/al-ettifaq-ncrXAWGn/?mid=OGqwlk0L . Cada CSV55col contém URLs FT/1T/2T, horário exibido e consultaUTC. Complementos: https://www.fotmob.com/es-419/matches/al-hazem-vs-al-qadsiah/9jk10q4 e https://www.fotmob.com/matches/al-ahli-vs-al-ettifaq/2i7fg11 .',
 '','## Revalidação do preliminar','',
 'As23 linhas foram reapuradas contra os resultados finais, incluindo as21 antes classificadas e as2 pendências explicitamente identificadas. Provisório informado:18A3E2N/D; final20A3E0N/D. O mapa original dos21 resultados individuais não foi localizado; não se afirma que cada classificação provisória era idêntica. O estudo congelado permite conferir todas as decisões e linhas na auditoria individual.',
 '','## Erros e aprendizagem','',
 'Al Hazem: Over25,5 finalizações FT errou (21, déficit4,5), assim como Over11,5 no1T (9, déficit2,5). São dois sinais dependentes do mesmo jogo. A média histórica FT28 e1T13,6 superestimou o volume observado. Sete gols no jogo não implicam muitas finalizações: Al-Qadsiah fez6gols em16tentativas,11no alvo; isso descreve eficiência elevada, não prova causa tática.',
 'Al Ahli: Over1,5 gols2T errou (1), embora tenham ocorrido18finalizações totais e6no alvo no período. Volume e conversão diferem; manter mercados separados. As frequências foram reproduzidas nos10IDs originais de cada jogo, sem usar resultados posteriores no cálculo. Nenhuma previsão antiga foi refeita.',
 'No15/12, frequência7/10 não é grupo independente do8/10 ou Elite: todos compartilham apenas2partidas. Elite2/2 tem IC95% Wilson34,24–100%, insuficiente para declarar superioridade. Linhas com média abaixo do limiar, como no alvo FT de Al Ahli (média10,1, linha10,5), não provam erro de frequência; média e proporção de excedências medem propriedades diferentes. Regra exata de produção não foi alterada nem reclassificada.',
 'No consolidado, comparar mercados e frequências pelos tamanhos de amostra e intervalos no ranking. A análise anterior de filtros foi preservada: aumento aparente de taxa com cobertura menor não constitui melhoria independente. Nenhum filtro novo promovido nesta execução.',
 '','## Dependência e robustez','',
 'Wilson95% solicitado é calculado por sinal e pode ser otimista sob correlação. O CSV inclui bootstrap de partidas com5.000reamostragens estratificadas por dia, semente12152026, somente em grupos com pelo menos10jogos. Não se publica um IC bootstrap de robustez para15/12, pois há apenas2partidas. No consolidado, toda a partida é reamostrada com seus mercados/períodos juntos. Multiplicidade de cortes e composição de ligas limitam conclusões. Referência gráfica50% é visual, não limiar de lucro ou ponto de equilíbrio.',
 '','## Base e validação','',
 'Base5959 confirmada pelo SHA256 do arquivo no Drive e na cópia local; 5959registros anteriores preservados campo a campo. Dois IDs novos completos; base5961,55colunas,sem duplicação.16conferências de período por equipe/mercado,24somas mandante+visitante e12comparações SOT≤finalizações passaram. Os48valores novos são leituras diretas; FT=1T+2T foi teste, não preenchimento.',
 'O consolidado preserva a qualidade anterior: Rosario × River em12/12 tem seis valores FT90 derivados, identificados no fechamento original, excluindo prorrogação/pênaltis. Não declarar que todos os dados de12–15foram leituras diretas. A base experimental não é declarada integralmente atualizada em todas as ligas.',
 '','## Apostas e pendências residuais','',
 'Apostas efetivamente realizadas, odds, stake, lucro e ROI de15/12:N/D, sem comprovantes localizados nas referências. Sinais estatísticos não são apostas. Nenhuma pendência estatística nas duas partidas; restam documentação individual do preliminar, divergência histórica de agenda registrada, homologação formal de recência/TS e comprovação de eventuais apostas. Manter bloqueio de recência.',
 'Sem alteração emLV4/Elite,Radar,659jogos pessoais,Android ouprodução. CP18,CP19 e todas as entregas anteriores preservados. Sem merge ou deploy.','']
 if day=='CONSOLIDADO_12_15':
  r=ss['LV4_TOTAL'];rep+=['IC95% Wilson consolidado: '+str(r['ic95_wilson_inf'])+'–'+str(r['ic95_wilson_sup'])+'%; bootstrap por partida: '+str(r['ic95_cluster_inf'])+'–'+str(r['ic95_cluster_sup'])+'%.','']
 (O/name).write_text('\n'.join(rep),encoding='utf-8')
cp=json.load(open(O/'CHECKPOINT_FINAL.json'));cp.update(status='CONCLUIDO_DOCUMENTAL',direct_values=48,derived_values=0,pending_statistics=0,preliminary_cell_map_found=False,models_changed=False,recency_block=True);(O/'CHECKPOINT_FINAL.json').write_text(json.dumps(cp,ensure_ascii=False,indent=2))
state=json.load(open(S/'ESTADO_ATUAL.json'));state['latest_postgame_15dec']={'id':cp['registro_id'],'status':cp['status'],'games':2,'signals':23,'hits':20,'errors':3,'abster':1,'elite_hits':2,'elite_errors':0,'nd':0,'native_ts':False,'path':'POSJOGO/F360-POS-20261215-RECUP-WORK/RELATORIO_FINAL_20261215.md'};state['latest_experimental_recovery_15dec']={'before':5959,'new':2,'games':5961,'columns':55,'last_match_date':'2026-12-15','coverage_homologated':False,'drive_folder':'https://drive.google.com/drive/folders/1sHUIsnRJKmfrs-zRQ9er08o_Oyfr_lHc'};state['latest_consolidated_12_15dec']={'games':82,'signals':882,'hits':627,'errors':255,'abster':102,'elite_hits':84,'elite_errors':18,'path':'POSJOGO/F360-POS-20261215-RECUP-WORK/RELATORIO_CONSOLIDADO_12_15_DEZ.md'};state['as_of_date_brt']='2026-12-15';state['latest_verified_postgame_imported_to_hub']=cp['registro_id'];(O/'ESTADO_ATUAL.json').write_text(json.dumps(state,ensure_ascii=False,indent=2))
idx=rd(S/'INDICE_REGISTROS.csv')
for rid,day,name,obs in [('F360-POS-20261215-RECUP-WORK','2026-12-15','RELATORIO_FINAL_20261215.md','2j24cel23sinais20A3E1ABSTER2Elite;5961base;semROI'),('F360-POS-CONSOLIDADO-20261212-15','2026-12-15','RELATORIO_CONSOLIDADO_12_15_DEZ.md','82j984cel882sinais627A255E102ABSTER;102Elite84A18E;semROI')]:
 idx.append(dict(zip(idx[0],[rid,'POSJOGO',day,'gols_finalizacoes_chutes_no_gol_escanteios_FT_1T_2T','Flashscore_visual','FINAL_DOCUMENTAL_BLOQUEADO_RECENCIA','POSJOGO/F360-POS-20261215-RECUP-WORK/'+name,'NAO',obs])))
wr('INDICE_REGISTROS.csv',idx)
manifest={'status':'APROVADO_ESTRUTURAL_DOCUMENTAL','before':5959,'new':2,'after':5961,'columns':55,'previous_rows_unchanged':5959,'unique_ids':5961,'duplicates':0,'direct_values':48,'period_team_checks':16,'team_total_checks':24,'sot_checks':12,'frozen_cells_unchanged':24,'replay_signals':23,'replay_errors':0,'pending_statistics':0,'models_changed':False,'merge':False,'deploy':False,'sha256':{p.name:sha(p) for p in sorted(O.iterdir()) if p.is_file() and p.name!='MANIFESTO_VALIDACAO.json'},'source_sha256':{p.name:sha(p) for p in S.iterdir() if p.is_file()},'scripts_sha256':{p.name:sha(p) for p in P.glob('*.py')}}
(O/'MANIFESTO_VALIDACAO.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
print(json.dumps({'15':summary['2026-12-15'],'consolidado':summary['CONSOLIDADO_12_15']},ensure_ascii=False))
