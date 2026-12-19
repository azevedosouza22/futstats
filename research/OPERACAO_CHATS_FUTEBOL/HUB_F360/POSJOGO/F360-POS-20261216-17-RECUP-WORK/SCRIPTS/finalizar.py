import pathlib,csv,json,hashlib,collections,math,io,statistics
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=pathlib.Path(__file__).parent;S=P/'source';O=P/'out'
def rd(p):return list(csv.DictReader(open(p,encoding='utf-8-sig')))
def wr(n,rows):
 fields=list(dict.fromkeys(k for r in rows for k in r))
 with open(O/n,'w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
a=rd(O/'AUDITORIA_INDIVIDUAL_16_17.csv');past=list(csv.DictReader(io.StringIO(json.load(open(S/'ANTERIOR.json'))['csv'].lstrip('\ufeff'))))
assert len(past)==984 and collections.Counter(x['resultado'] for x in past)=={'ACERTO':627,'ERRO':255,'ABSTER':102}
regular=[r for r in a if r['classe_original']=='PREJOGO_DOCUMENTAL'];sim=[r for r in a if r['classe_original']=='SIMULACAO_TARDIA'];allrows=past+regular
assert len(a)==60 and len(regular)==48 and len(sim)==12
assert len(allrows)==1032 and len(set(x['decisao_id'] for x in allrows))==1032
assert not ({x['decisao_id'] for x in sim}&{x['decisao_id'] for x in allrows})
assert len(set(x['jogo_key'] for x in allrows))==86
wr('AUDITORIA_CONSOLIDADA_12_17.csv',allrows);wr('AUDITORIA_SIMULACAO_TARDIA.csv',sim)
inc=rd(O/'BASE_INCREMENTAL_55COL.csv');old=rd(S/'BASE_ORIGEM_5961_55COL.csv');base=rd(O/'BASE_EXPERIMENTAL_F360_1617DEZ_5966_55COL.csv')
assert len(base)==5966 and len(inc)==5 and base[:5961]==old and len(set(r['id_fonte'] for r in base))==5966
assert all(len(r)==55 for r in base)
# Reuse validated Wilson + match bootstrap implementation, with this coorte only.
keys=list(dict.fromkeys(x['jogo_key'] for x in allrows));ki={k:i for i,k in enumerate(keys)};rng=np.random.default_rng(12172026);B=5000;W=np.zeros((B,len(keys)),dtype=int)
for d in ['12DEC','13DEC','14DEC','15DEC','16DEC','17DEC']:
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
  r.update(ic95_cluster_inf=round(q[0]*100,4),ic95_cluster_sup=round(q[1]*100,4),cluster_metodo='BOOTSTRAP_PARTIDA_ESTRATIFICADO_DIA_B5000_SEED12172026')
 return r

scopes=['LV4_TOTAL','LV4_CONVENCIONAL','ELITE']
def sub(rows,m):return rows if m=='LV4_TOTAL' else [r for r in rows if (r['elite_original']=='SIM')==(m=='ELITE')]
days=['2026-12-12','2026-12-13','2026-12-14','2026-12-15','2026-12-16','2026-12-17','CONSOLIDADO_12_17','SIMULACAO_TARDIA_17']
def dayrows(d):return allrows if d=='CONSOLIDADO_12_17' else sim if d=='SIMULACAO_TARDIA_17' else [r for r in allrows if r['data_prevista']==d]
rank=[]
for d in days:
 for met in scopes:
  rows=sub(dayrows(d),met);groups=[('GERAL','TODOS',rows)]
  for col,dim,vals in [('mercado','MERCADO',['Gols','Finalizações','Chutes no gol','Escanteios']),('periodo','PERIODO',['FT','1T','2T']),('direcao','DIRECAO',['Over','Under'])]:
   groups += [(dim,v,[x for x in rows if x[col]==v]) for v in vals]
  groups += [('FREQUENCIA',v,[x for x in rows if x['ocorrencias']+'/'+x['amostra']==v]) for v in ['7/10','8/10','9/10','10/10','7/9','8/9']]
  groups += [('MERCADO_PERIODO',m+' / '+p,[x for x in rows if x['mercado']==m and x['periodo']==p]) for m in ['Gols','Finalizações','Chutes no gol','Escanteios'] for p in ['FT','1T','2T']]
  groups += [('METODO_MERCADO',met+' / '+m,[x for x in rows if x['mercado']==m]) for m in ['Gols','Finalizações','Chutes no gol','Escanteios']]
  for dim,label,rs in groups:rank.append(dict(coorte=d,metodo=met,dimensao=dim,grupo=label,excluido_prejogo=d=='SIMULACAO_TARDIA_17',**stat(rs)))
rank.sort(key=lambda r:(r['coorte'],r['metodo'],r['dimensao'],-float(r['taxa_pct'] or -1),-r['n'],r['grupo']));wr('RANKING_IC95.csv',rank)
def plotpanel(ax,rs,title):
 rs=sorted([r for r in rs if r['n']],key=lambda r:-r['taxa_pct'])
 for i,r in enumerate(rs):
  p=r['taxa_pct'];ax.barh(i,p,height=.65,color='#239b65');ax.barh(i,100-p,left=p,height=.65,color='#d85858');ax.errorbar(p,i,xerr=[[p-r['ic95_wilson_inf']],[r['ic95_wilson_sup']-p]],fmt='o',color='#162e40',capsize=4)
 ax.set_yticks(range(len(rs)),[f"{r['grupo']}\n{r['taxa_pct']:.1f}% · {r['acertos']}A/{r['erros']}E · n={r['n']}" for r in rs],fontsize=9);ax.invert_yaxis();ax.set_xlim(0,100);ax.axvline(50,color='#222',ls='--');ax.set_title(title,weight='bold');ax.set_xlabel('Percentual · intervalo: Wilson 95%');ax.spines[['top','right']].set_visible(False)
def chart(d,name):
 fig,axs=plt.subplots(2,2,figsize=(17,11))
 for ax,dim,title in zip(axs.flat,['GERAL','MERCADO','PERIODO','FREQUENCIA'],['Métodos (Elite é subconjunto)','Mercados','Períodos','Frequência histórica']):
  rr=[r.copy() for r in rank if r['coorte']==d and r['dimensao']==dim and (dim=='GERAL' or r['metodo']=='LV4_TOTAL')]
  if dim=='GERAL':
   for r in rr:r['grupo']=r['metodo']
  plotpanel(ax,rr,title)
 fig.suptitle('F360 · '+d+'\nVerde: acertos · vermelho: erros · fechamento documental',fontsize=17,weight='bold')
 fig.text(.02,.015,'Linha50% é referência visual, sem odds/ROI. Sinais da mesma partida são dependentes.\nSimulação tardia excluída de todo consolidado pré-jogo. Bloqueio de recência mantido; sem homologação prospectiva.',fontsize=10)
 fig.tight_layout(rect=[0,.07,1,.92]);fig.savefig(O/name,dpi=150);plt.close(fig)
for d,n in [('CONSOLIDADO_12_17','RANKING_VISUAL_IC95.png'),('2026-12-16','RANKING_20261216_IC95.png'),('2026-12-17','RANKING_20261217_IC95.png'),('SIMULACAO_TARDIA_17','RANKING_SIMULACAO_TARDIA_IC95.png')]:chart(d,n)
fig,axs=plt.subplots(1,3,figsize=(22,12))
for ax,dim,title in zip(axs,['MERCADO_PERIODO','METODO_MERCADO','DIRECAO'],['Mercado × período','Método × mercado','Over / Under']):
 rr=[r.copy() for r in rank if r['coorte']=='CONSOLIDADO_12_17' and r['dimensao']==dim and (dim=='METODO_MERCADO' or r['metodo']=='LV4_TOTAL')];plotpanel(ax,rr,title)
fig.suptitle('F360 · consolidado12–17 · cruzamentos · Wilson95%',fontsize=18);fig.text(.02,.015,'Under não consta nos estudos: n=0, taxa/IC N/D. Linha50% apenas referência visual. Simulação tardia excluída.',fontsize=10);fig.tight_layout(rect=[0,.05,1,.94]);fig.savefig(O/'RANKING_CRUZAMENTOS_IC95.png',dpi=140);plt.close(fig)
summary={d:{m:stat(sub(dayrows(d),m)) for m in scopes} for d in days}
counts=collections.Counter(r['resultado'] for r in allrows);assert counts=={'ACERTO':651,'ERRO':268,'ABSTER':113}
result={'status':'CONCLUIDO_DOCUMENTAL','new_games':5,'values':120,'direct':120,'derived':0,'before':5961,'after':5966,'regular_new_signals':37,'regular_new_cells':48,'late_simulation_signals':12,'excluded_late_from_consolidated':True,'summary':summary,'pending_statistics':0,'odds':None,'roi':None,'recency_block':True,'models_changed':False,'merge':False,'deploy':False}
(O/'RESULTADOS.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
def tab(rs):
 def fmt(r):
  return f"{r['taxa_pct']}%" if r['n'] else 'N/D'
 return '|Grupo|🟢|🔴|n|Taxa|Wilson95%|ABSTER|N/D|VOID|\n|---|---:|---:|---:|---:|---|---:|---:|---:|\n'+'\n'.join(f"|{label}|{r['acertos']}|{r['erros']}|{r['n']}|{fmt(r)}|"+(f"{r['ic95_wilson_inf']}–{r['ic95_wilson_sup']}%" if r['n'] else 'N/D')+f"|{r['abster']}|{r['nd']}|{r['void']}|" for label,r in rs)+'\n'
def breakdown(d):
 text=[]
 for m in scopes:
  text+=['### '+m,'']
  for dim in ['MERCADO','PERIODO','FREQUENCIA','MERCADO_PERIODO','DIRECAO','METODO_MERCADO']:
   text+=['**'+dim+'**','',tab([(r['grupo'],r) for r in rank if r['coorte']==d and r['metodo']==m and r['dimensao']==dim])]
 return text
common=['## Fontes e validação','',
 'Cinco partidas do Flashscore confirmadas por ID/data. FT90,1T e2T lidos individualmente; gols nos cabeçalhos do sumário.120valores diretos, zero derivados;40conferências FT=1T+2T,60somas mandante+visitante e30comparações SOT≤finalizações aprovadas. Nenhum campo estatístico vazio; zeros observados. Sem prorrogação/disputa de pênaltis nestes jogos; pênaltis durante o jogo pertencem ao tempo regulamentar.',
 'Os cinco IDs são inéditos. Base5961 preservada campo a campo; cópia5966/55colunas. A inclusão de estatísticas de Al Riyadh não torna sua simulação pré-jogo. Snapshot original da base,estudos congelados,amostras e resultados anteriores preservados. A cobertura completa das ligas não foi homologada.',
 'Al Hilal: FlashscoreFT22–1 finalizações (23total),1T11–0 (11),2T11–1 (12). FotMob confirmaFT22–1. Os valores numéricos externos que originaram a divergência preliminar não foram fornecidos; não foram inventados. A divergência está resolvida para a apuração por leitura direta, com confirmação complementar: https://www.fotmob.com/en-GB/matches/al-hilal-vs-abha/5dfev1l .',
 'Al-Fayha×AlNassr: Flashscore13hBRT versus14h30no estudo, diferença de agenda registrada sem modificar original. Datas reais16e17/12. URLs por período e horaUTC da consulta no CSV/LOTE_01.json.',
 '','## Limites e preservação','',
 'Classificação documental bloqueada por recência; sem comprovação TS nativo. Pré-jogo documental não equivale a previsão prospectiva homologada. Apostas,odds,stake,lucro eROI:N/D. Nenhum bilhete foi fornecido nesta missão. Nenhuma alteração em modelos,Radar,659pessoais,Android ouprodução. Sem merge/deploy.',
 'O mapa individual dos8resultados provisórios de AlHilal não foi localizado no HUB/Drive consultados; todos9sinais originais foram reapurados. A pendência conhecidaSOT2T foi resolvida comoERRO (2contraOver2,5). Não declarar confirmação célula-a-célula de um mapa preliminar indisponível.',
 'Wilson assume sinais Bernoulli individuais; FT/1T/2T são correlacionados. O ranking inclui bootstrap por partida,5.000reamostragens estratificadas por dia, semente12172026, apenas com≥10partidas. AlHilal tem1partida e os novos dias têm1ou3; sem ICbootstrap robusto para esses grupos. Ranking não demonstra superioridade; muitas comparações exploratórias sem ajuste de multiplicidade.',
 'O consolidado12–17 reaproveita82jogos anteriores e adiciona4pré-jogos documentais:86jogos,1032indicadores,919sinais,651A268E,113ABSTER. Os12sinais tardios estão excluídos. Dados anteriores deRosario12/12 conservam6valoresFT90 derivados identificados; não declarar toda a série como leitura direta.',
 'Pendências estatísticas finais:zero. Residuais documentais: mapa preliminar não localizado,agenda divergente registrada,bloqueio recência/TS eapostas sem comprovação.','']
raw=json.load(open(O/'LOTE_01.json'))
for d,name in [('2026-12-16','RELATORIO_FINAL_20261216.md'),('2026-12-17','RELATORIO_FINAL_20261217.md'),('SIMULACAO_TARDIA_17','RELATORIO_SIMULACAO_TARDIA_20261217.md'),('CONSOLIDADO_12_17','RELATORIO_CONSOLIDADO_12_17_DEZ.md')]:
 rep=['# F360 — '+d+' — fechamento definitivo documental','',tab([(m,summary[d][m]) for m in scopes])]
 if d=='SIMULACAO_TARDIA_17':rep+=['**SIMULAÇÃO TARDIA:5acertos,7erros;Elite1/1. Fora dos rankings pré-jogo e de toda métrica prospectiva. Não houve geração de nova previsão: somente liquidação das12linhas já registradas.**','']
 if d=='2026-12-16':rep+=['3jogos,36células,28sinais,20A8E,8ABSTER. Elite1A1E/2. Nenhuma previsão original substituída.','']
 if d=='2026-12-17':rep+=['AlHilal1–0Abha:9sinais,4A5E,3ABSTER. EscanteiosFT5,1T3,2T2:três erros. SOT2T2,Over2,5:erro; resultado antespendente. Elitegols2TOver0,5:acerto. SimulaçãoAlRiyadh0–2AlIttihad está segregada.','']
 rep+=['## Evolução diária sem simulação tardia','',tab([(day,summary[day]['LV4_TOTAL']) for day in days if day.startswith('2026')])]+breakdown(d)
 rep+=['## Valores individuais novos','', '|Confronto/período|GolsM–V|FinalizaçõesM–V|NoalvoM–V|EscanteiosM–V|','|---|---:|---:|---:|---:|']
 for j in raw:
  for per,v in zip(['FT','1T','2T'],j['values']):rep+=['|'+j['home']+'×'+j['away']+'/'+per+'|'+'|'.join(f'{v[i]}–{v[i+1]}' for i in range(0,8,2))+'|']
 rep+=['']+common
 r=summary[d]['LV4_TOTAL']
 if r['ic95_cluster_inf']!='':rep+=['IC95%bootstrap por partida: '+str(r['ic95_cluster_inf'])+'–'+str(r['ic95_cluster_sup'])+'%.','']
 (O/name).write_text('\n'.join(rep),encoding='utf-8')
# Learning is observational replay, not retuned forecasts.
learn=['# Aprendizagem F360 —16/17dez','',
 'Os49sinais originais (37documentais+12tardios) tiveram frequências e médias reproduzidas nos respectivos10IDs, na precisão publicada. ZeroIDs ausentes,duplicados ou com data futura. Simulação preservada como tardia mesmo usando somente históricos anteriores: cronologia dos insumos não prova antecedência da emissão.',
 '','## Escanteios AlHilal×Abha','',
 '|Período|Média histórica total|Linha|Real|Real−linha|','|---|---:|---:|---:|---:|','|FT|10,4|Over8,5|5|−3,5|','|1T|5,5|Over4,5|3|−1,5|','|2T|4,9|Over4,5|2|−2,5|',
 '','São3erros correlacionados em1partida. Os10históricos encerram em30/31outubro:47dias desde o mais recente deAlHilal,48desde o deAbha. A janela total chega a12/13setembro. O efeito causal da desatualização não pode ser isolado sem grupo contemporâneo comparável.',
 'AlHilal produziu4escanteios contra média própria7,6nos5históricos (desvio-padrão4,51); Abha1contra4,6(desvio3,78). Casa/fora: AlHilal3amostras emcasa,média10,67;Abha3amostras fora,média2,67. Contexto e adversários variam; esses n=3não permitem calibração confiável. A soma das médias deprodução própria não é a média de totais usada pelo estudo; não trocar métricas retrospectivamente.',
 'Olimiar2T4,5ficou apenas0,4abaixo da média histórica4,9; margem pequena pode ser vulnerável. FT teve margem1,9mas também errou. Uma margem maior não teria garantido este resultado. Frequência7/10deescanteios falhou nos3períodos; isso não valida Under por inversão.',
 '','## Comparação com dias anteriores','',
 'Há variação material por dia:16dez20/28(71,43%),17dez4/9(44,44%). A anterior série12–15era627/882(71,09%). O consolidado regular passa a651/919(70,84%). Não usar1partida para diagnosticar falha geral doLV4oupromover filtro.',
 'Os12sinais tardios5A7E não entram em nenhuma dessas taxas. SeuElite1/1não é evidência prospectiva. A coorte documental nova tem4jogos; os3sinaisElite se distribuem em3deles. Doisacertos em3sinais não comprovam vantagem.',
 '','## Rankings diagnósticos consolidados','',tab([(r['grupo'],r) for r in rank if r['coorte']=='CONSOLIDADO_12_17' and r['metodo']=='LV4_TOTAL' and r['dimensao']=='MERCADO']),tab([(r['grupo'],r) for r in rank if r['coorte']=='CONSOLIDADO_12_17' and r['metodo']=='LV4_TOTAL' and r['dimensao']=='PERIODO']),tab([(r['grupo'],r) for r in rank if r['coorte']=='CONSOLIDADO_12_17' and r['metodo']=='LV4_TOTAL' and r['dimensao']=='FREQUENCIA']),
 'Os resultados7/9e8/9anteriores são separados. Grupos10/10/Elite têm intervalos amplos, não são certeza. Oranking por frequência mistura mercados e ligas; composição e correlação impedem interpretar diferenças como efeito causal da frequência.',
 '','## Hipóteses experimentais preservadas','',
 'Candidatos para protocolo futuro: limite de idade do histórico por equipe; mínima margem relativa; consistência por período; estratificação por adversário/casa-fora; abstenção por qualidade da amostra. Não foram ajustados novos limiares para acertar este jogo. Estudos experimentais anteriores preservados sem promoção. Próximo teste exige protocolo anterior à emissão,baseatualizada,coorte temporal independente,comparação pareada porpartida e custo deabstenção.',
 'PERFIS_ESCANTEIOS_HILAL_ABHA.csv registraIDs,adversários,valores,casa/fora;REPLAY_HISTORICO.csv registra reprodução porlinha. Nenhum modelo deprodução alterado. Bloqueio de recência mantido.','']
(O/'RELATORIO_APRENDIZAGEM.md').write_text('\n'.join(learn),encoding='utf-8')
# New incremental exact requested filename.
(O/'INCREMENTAL_16_17_DEZ_55COL.csv').write_bytes((O/'BASE_INCREMENTAL_55COL.csv').read_bytes())
cp=json.load(open(O/'CHECKPOINT_FINAL.json'));cp.update(status='CONCLUIDO_DOCUMENTAL_SIMULACAO_SEGREGADA',pending_statistics=0,direct_values=120,derived_values=0,regular_signals=37,regular_hits=24,regular_errors=13,late_signals=12,late_hits=5,late_errors=7,recency_block=True);(O/'CHECKPOINT_FINAL.json').write_text(json.dumps(cp,ensure_ascii=False,indent=2))
state=json.load(open(S/'ESTADO_ATUAL.json'));state['as_of_date_brt']='2026-12-18';state['latest_postgame_16_17dec']={'id':cp['registro_id'],'status':cp['status'],'regular_games':4,'regular_signals':37,'regular_hits':24,'regular_errors':13,'abster':11,'nd':0,'late_simulation':{'games':1,'signals':12,'hits':5,'errors':7,'excluded':True},'path':'POSJOGO/F360-POS-20261216-17-RECUP-WORK/RELATORIO_FINAL_20261217.md','native_TS':False};state['latest_experimental_recovery_16_17dec']={'before':5961,'new':5,'games':5966,'columns':55,'last_match_date':'2026-12-17','coverage_homologated':False};state['latest_consolidated_12_17dec']={'games':86,'signals':919,'hits':651,'errors':268,'abster':113,'late_simulation_excluded':12,'path':'POSJOGO/F360-POS-20261216-17-RECUP-WORK/RELATORIO_CONSOLIDADO_12_17_DEZ.md'};state['latest_verified_postgame_imported_to_hub']=cp['registro_id'];(O/'ESTADO_ATUAL.json').write_text(json.dumps(state,ensure_ascii=False,indent=2))
idx=rd(S/'INDICE_REGISTROS.csv')
for rid,date,name,obs in [('F360-POS-20261216-FINAL','2026-12-16','RELATORIO_FINAL_20261216.md','3j28sinais20A8E8ABSTER'),('F360-POS-20261217-FINAL','2026-12-17','RELATORIO_FINAL_20261217.md','1j9sinais4A5E3ABSTER'),('F360-SIM-TARDIA-20261217','2026-12-17','RELATORIO_SIMULACAO_TARDIA_20261217.md','12sinais5A7E;EXCLUIDO_PREJOGO'),('F360-CONSOLIDADO-20261212-17','2026-12-17','RELATORIO_CONSOLIDADO_12_17_DEZ.md','86j919sinais651A268E113ABSTER;simulacaoexcluida')]:
 idx.append(dict(zip(idx[0],[rid,'SIMULACAO_TARDIA' if 'SIM-TARDIA' in rid else 'POSJOGO',date,'gols_finalizacoes_chutes_no_gol_escanteios_FT_1T_2T','Flashscore_visual','DOCUMENTAL_BLOQUEADO_RECENCIA','POSJOGO/F360-POS-20261216-17-RECUP-WORK/'+name,'NAO',obs])))
wr('INDICE_REGISTROS.csv',idx)
manifest={'status':'APROVADO_ESTRUTURAL_DOCUMENTAL','before':5961,'new':5,'after':5966,'columns':55,'unchanged_previous_rows':5961,'unique_ids':5966,'duplicates':0,'direct_values':120,'derived_values':0,'period_team_checks':40,'team_total_checks':60,'sot_checks':30,'frozen_cells_unchanged':60,'replay':49,'regular_new_signals':37,'late_excluded_signals':12,'sim_exclusion_verified':True,'statistics_pending':0,'merge':False,'deploy':False,'models_changed':False,'sha256':{f.name:sha(f) for f in O.iterdir() if f.is_file() and f.name!='MANIFEST_SHA256.json'},'sources_sha256':{f.name:sha(f) for f in S.iterdir() if f.is_file()},'scripts_sha256':{f.name:sha(f) for f in P.glob('*.py')}}
(O/'MANIFEST_SHA256.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
print(json.dumps({d:summary[d] for d in ['2026-12-16','2026-12-17','SIMULACAO_TARDIA_17','CONSOLIDADO_12_17']},ensure_ascii=False))
