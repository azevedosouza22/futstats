import pathlib,csv,json,datetime,collections,hashlib,math,statistics,unicodedata
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=pathlib.Path(__file__).parent;S=P/'source';O=P/'out'
def rd(p):return list(csv.DictReader(open(p,encoding='utf-8-sig')))
def wr(name,rows):
 with open(O/name,'w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
a=rd(O/'AUDITORIA_INDIVIDUAL.csv');f=rd(S/'DECISOES_408_CONGELADAS.csv');b=rd(O/'BASE_EXPERIMENTAL_F360_1314DEZ_5959_55COL.csv');old=rd(S/'BASE_ORIGEM_5913_55COL.csv');inc=rd(O/'BASE_INCREMENTAL_55COL.csv')
assert len(a)==552 and len(inc)==46 and len(b)==5959 and b[:5913]==old
assert len({r['id_fonte'] for r in b})==5959 and all(len(r)==55 for r in b)
assert all(all(x[k]==y[k] for k in y) for x,y in zip(a,f))
assert all(x['resultado'] in ['ACERTO','ERRO','ABSTER'] for x in a)
keys=list(dict.fromkeys(x['jogo_key'] for x in a));ki={k:i for i,k in enumerate(keys)}
rng=np.random.default_rng(13142026);B=5000
W=np.zeros((B,len(keys)),dtype=int)
for d in ['13DEC','14DEC']:
 inds=[i for i,k in enumerate(keys) if d in k];draw=rng.choice(inds,size=(B,len(inds)),replace=True)
 for j in range(len(inds)):np.add.at(W,(np.arange(B),draw[:,j]),1)
def vec(rows):
 h=np.zeros(len(keys));n=np.zeros(len(keys))
 for x in rows:
  if x['resultado'] in ['ACERTO','ERRO']:i=ki[x['jogo_key']];n[i]+=1;h[i]+=x['resultado']=='ACERTO'
 return h,n
def boot(rows):
 h,n=vec(rows);den=W@n;num=W@h
 return np.divide(num,den,out=np.full(B,np.nan),where=den>0)
def st(rows):
 c=collections.Counter(x['resultado'] for x in rows);h,e=c['ACERTO'],c['ERRO'];n=h+e;k=len({x['jogo_key'] for x in rows if x['resultado'] in ['ACERTO','ERRO']})
 out=dict(acertos=h,erros=e,n=n,jogos=k,nd=c['N_D'],abster=c['ABSTER'],void=c['VOID'],taxa_pct='',ic95_wilson_inf='',ic95_wilson_sup='',ic95_cluster_inf='',ic95_cluster_sup='')
 if n:
  p=h/n;z=1.959963984540054;den=1+z*z/n;cen=(p+z*z/(2*n))/den;delta=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
  q=np.nanquantile(boot(rows),[.025,.975]) if k>1 else [np.nan,np.nan]
  out.update(taxa_pct=round(p*100,4),ic95_wilson_inf=round((cen-delta)*100,4),ic95_wilson_sup=round((cen+delta)*100,4),ic95_cluster_inf=round(q[0]*100,4) if k>1 else '',ic95_cluster_sup=round(q[1]*100,4) if k>1 else '')
 return out
def scope(rows,s):return rows if s=='LV4_TOTAL' else [x for x in rows if (x['elite_original']=='SIM')==(s=='ELITE')]
days=['2026-12-13','2026-12-14','CONSOLIDADO'];scopes=['LV4_TOTAL','LV4_CONVENCIONAL','ELITE'];rank=[]
for day in days:
 rows=a if day=='CONSOLIDADO' else [x for x in a if x['data_prevista']==day]
 for met in scopes:
  rr=scope(rows,met)
  groups=[('GERAL','TODOS',rr)]
  for col,dim,vals in [('mercado','MERCADO',['Gols','Finalizações','Chutes no gol','Escanteios']),('periodo','PERIODO',['FT','1T','2T']),('direcao','DIRECAO',['Over','Under'])]:
   groups += [(dim,v,[x for x in rr if x[col]==v]) for v in vals]
  freqs=['7/10','8/10','9/10','10/10','7/9','8/9','9/9']
  groups += [('FREQUENCIA',v,[x for x in rr if x['ocorrencias']+'/'+x['amostra']==v]) for v in freqs]
  groups += [('MERCADO_PERIODO',m+' / '+p,[x for x in rr if x['mercado']==m and x['periodo']==p]) for m in ['Gols','Finalizações','Chutes no gol','Escanteios'] for p in ['FT','1T','2T']]
  for dim,label,subset in groups:rank.append(dict(data=day,metodo=met,dimensao=dim,grupo=label,**st(subset)))
rank.sort(key=lambda r:(r['data'],r['metodo'],r['dimensao'],-float(r['taxa_pct'] or -1),-r['n'],r['grupo']))
wr('RANKING_IC95.csv',rank)
def chart(name,day,met):
 fig,axs=plt.subplots(2,2,figsize=(17,11))
 for ax,dim,title in zip(axs.flat,['GERAL','MERCADO','PERIODO','FREQUENCIA'],['Métodos','Mercados','Períodos','Frequência histórica (denominador original)']):
  if dim=='GERAL':rows=[r|{'grupo':{'LV4_TOTAL':'Total (inclui Elite)','LV4_CONVENCIONAL':'LV4 convencional','ELITE':'Elite'}[r['metodo']]} for r in rank if r['data']==day and r['dimensao']=='GERAL' and r['n']]
  else:rows=[r for r in rank if r['data']==day and r['metodo']==met and r['dimensao']==dim and r['n']]
  rows=sorted(rows,key=lambda r:-r['taxa_pct'])
  for i,r in enumerate(rows):
   p=r['taxa_pct'];ax.barh(i,p,color='#239b65',height=.65);ax.barh(i,100-p,left=p,color='#d85858',height=.65)
   ax.errorbar(p,i,xerr=[[p-r['ic95_wilson_inf']],[r['ic95_wilson_sup']-p]],fmt='o',color='#152938',capsize=4,zorder=3)
  ax.set_yticks(range(len(rows)),[f"{r['grupo']}\n{r['taxa_pct']:.1f}% · {r['acertos']}A/{r['erros']}E · n={r['n']}" for r in rows],fontsize=10);ax.invert_yaxis();ax.set_xlim(0,100);ax.axvline(50,color='#222',ls='--',lw=1.3);ax.set_title(title,weight='bold');ax.set_xlabel('Percentual · ponto e intervalo: acerto / Wilson95%');ax.spines[['top','right']].set_visible(False)
 fig.suptitle('F360 · '+day+' · '+met+'\nFechamento documental; verde=acertos · vermelho=erros',fontsize=17,weight='bold')
 fig.text(.02,.015,'Linha50%: referência visual, sem odds/break-even. Sinais correlacionados: bootstrap por partida disponível no CSV.\nBase desatualizada; previsões bloqueadas por recência; resultados não equivalem a apostas executadas.',fontsize=10)
 fig.tight_layout(rect=[0,.065,1,.92]);fig.savefig(O/name,dpi=160);plt.close(fig)
chart('RANKING_IC95.png','CONSOLIDADO','LV4_TOTAL')
for day in days:
 for met in ['LV4_CONVENCIONAL','ELITE']:
  chart('RANKING_'+day+'_'+met+'.png',day,met)
for day in days[:2]:chart('RANKING_'+day+'.png',day,'LV4_TOTAL')
# Error concentration and cluster design effect.
game=[]
for k in keys:
 rr=[x for x in a if x['jogo_key']==k];game.append(dict(jogo=k,mandante=rr[0]['mandante_original'],visitante=rr[0]['visitante_original'],data=rr[0]['data_prevista'],**st(rr)))
wr('DESEMPENHO_POR_JOGO.csv',game)
rankmap={(r['data'],r['metodo'],r['dimensao'],r['grupo']):r for r in rank}
rob=[]
for day in days:
 rows=a if day=='CONSOLIDADO' else [x for x in a if x['data_prevista']==day]
 h,n=vec(rows);N=n.sum();p=h.sum()/N;inds=n>0;k=inds.sum();variance=k/(k-1)*np.sum((h[inds]-p*n[inds])**2)/(N*N)
 iid=p*(1-p)/N
 rob.append(dict(data=day,jogos=int(k),n=int(N),se_cluster_pct=round(100*math.sqrt(variance),4),se_iid_pct=round(100*math.sqrt(iid),4),design_effect=round(variance/iid,4),n_efetivo_aprox=round(N/(variance/iid),2),**{key:rankmap[(day,'LV4_TOTAL','GERAL','TODOS')][key] for key in ['ic95_cluster_inf','ic95_cluster_sup']}))
wr('ROBUSTEZ_CLUSTER.csv',rob)
learn=json.load(open(O/'APRENDIZAGEM_RESULTADOS.json'))
# Paired match bootstrap deltas for candidate cuts; descriptive and multiple comparisons unadjusted.
paired=[]
for day in days[:2]:
 rows=[x for x in a if x['data_prevista']==day and x['resultado'] in ['ACERTO','ERRO']]
 tests={'FREQ_8_10':lambda x:int(x['ocorrencias'])>=8,'FREQ_9_10':lambda x:int(x['ocorrencias'])>=9,'MARGEM_REL_10PCT':lambda x:float(x['margem_relativa'])>=.1,'FREQ8_MARGEM10':lambda x:int(x['ocorrencias'])>=8 and float(x['margem_relativa'])>=.1}
 baseline=boot(rows)
 for name,fn in tests.items():
  subset=[x for x in rows if fn(x)];delta=boot(subset)-baseline;q=np.nanquantile(delta,[.025,.975])
  paired.append(dict(data=day,candidato=name,delta_pp=round(st(subset)['taxa_pct']-st(rows)['taxa_pct'],4),ic95_cluster_delta_inf=round(q[0]*100,4),ic95_cluster_delta_sup=round(q[1]*100,4)))
wr('COMPARACOES_PAREADAS_CLUSTER.csv',paired)
# Explanatory cases: actual performance, frozen sample means, variation and venue.
def norm(s):return ''.join(c for c in unicodedata.normalize('NFD',s.lower().replace('ø','o')) if unicodedata.category(c)!='Mn')
baseids={x['id_fonte']:x for x in old};games=json.load(open(S/'AGENDA_34.json'));gm={g['key']:g for g in games};profiles=[]
mm={'Gols':'gols','Finalizações':'finalizacoes','Chutes no gol':'chutes_no_alvo','Escanteios':'escanteios'};pm={'FT':'jogo','1T':'1t','2T':'2t'}
for key in ['F360-13DEC-08','F360-13DEC-20','F360-13DEC-31','F360-14DEC-03']:
 g=gm[key]
 for market in ['Finalizações','Escanteios']:
  for per in ['FT','1T','2T']:
   x=next(x for x in a if x['jogo_key']==key and x['mercado']==market and x['periodo']==per)
   for side,team,idslist in [('mandante',g['mandante'],g['historicos'][:5]),('visitante',g['visitante'],g['historicos'][5:])]:
    vals=[];homevals=[];awayvals=[];opps=[]
    for id,date in idslist:
     r=baseids[id];tm='mandante' if norm(team)==norm(r['mandante']) else 'visitante' if norm(team)==norm(r['visitante']) else None;assert tm,(team,r)
     value=int(r[mm[market]+'_'+tm+'_'+pm[per]]);vals.append(value);(homevals if tm=='mandante' else awayvals).append(value);opps.append(r['visitante'] if tm=='mandante' else r['mandante'])
    profiles.append(dict(jogo_key=key,equipe=team,lado_alvo=side,mercado=market,periodo=per,ids=';'.join(i for i,d in idslist),adversarios=';'.join(opps),valores=';'.join(map(str,vals)),media_producao=round(statistics.mean(vals),3),desvio_padrao=round(statistics.stdev(vals),3),n_casa=len(homevals),media_casa=round(statistics.mean(homevals),3) if homevals else '',n_fora=len(awayvals),media_fora=round(statistics.mean(awayvals),3) if awayvals else '',valor_real=x['mandante_real' if side=='mandante' else 'visitante_real'],media_total_congelada=x['media'],linha=x['linha'],resultado=x['resultado']))
wr('PERFIS_CASOS_ERROS.csv',profiles)
result={'status':'FECHAMENTO_DEFINITIVO_DOCUMENTAL','datas':['2026-12-13','2026-12-14'],'jogos':46,'indicadores':552,'sinais':505,'elite_subconjunto':65,'abster':47,'valores':1104,'diretos':1104,'derivados':0,'nd':0,'void':0,'base_antes':5913,'base_depois':5959,'novos':46,'por_dia_metodo':{day:{m:rankmap[(day,m,'GERAL','TODOS')] for m in scopes} for day in days},'robustez':rob,'aprendizagem':learn,'comparacoes_cluster':paired,'roi_real':None,'bilhetes_comprovados_localizados':0,'preliminar_individual_disponivel':False,'bloqueio_recencia_mantido':True,'modelos_promovidos':0,'merge':False,'deploy':False,'pendencias_estatisticas':[]}
(O/'RESULTADOS.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
def tab(rows):
 return '|Grupo|🟢|🔴|n|Taxa|IC95% Wilson|N/D|ABSTER|VOID|\n|---|---:|---:|---:|---:|---|---:|---:|---:|\n'+'\n'.join(f"|{label}|{r['acertos']}|{r['erros']}|{r['n']}|{r['taxa_pct']}%|{r['ic95_wilson_inf']}–{r['ic95_wilson_sup']}%|{r['nd']}|{r['abster']}|{r['void']}|" for label,r in rows)+'\n'
for day in days:
 rows=a if day=='CONSOLIDADO' else [x for x in a if x['data_prevista']==day]
 n_games=len(set(x['jogo_key'] for x in rows));res=st(rows)
 rep=['# F360 — '+day+' — fechamento definitivo documental','',f"{n_games} partidas; {len(rows)} indicadores; {res['n']} sinais avaliados, {res['acertos']} acertos, {res['erros']} erros, {res['abster']} ABSTER, zero N/D e zero VOID. Cobertura estatística100%. Linhas congeladas mantidas; bloqueio de recência mantido.",
 '','## Métodos sem dupla contagem','',tab([(m,st(scope(rows,m))) for m in scopes]),
 'Elite é subconjunto do total. LV4 convencional exclui Elite; ABSTER não entra no denominador. Não somar LV4 total com seus subconjuntos.',
 '','## Mercados, períodos, direção e frequências','']
 for met in scopes:
  rep += ['### '+met,'']
  for dim in ['MERCADO','PERIODO','DIRECAO','FREQUENCIA','MERCADO_PERIODO']:
   rep += ['**'+dim+'**','',tab([(r['grupo'],r) for r in rank if r['data']==day and r['metodo']==met and r['dimensao']==dim])]
 rep += ['','## Fontes e validação','',
 'Flashscore: sumário para gols1T/2T e FT; abas estatísticasFT/1T/2T para finalizações, no alvo e escanteios.1.104valores diretos nos46jogos; nenhum requer prorrogação ou pênaltis. CSV55col registra IDs, URLs por período, data real e consultaUTC; LOTES retêm valores originais. Zeros são observados, não preenchimentos. Viking teve leitura antes do carregamento completo, rejeitada e refeita por período antes da integração.',
 'Sofascore e FotMob consultados complementarmente em Groningen6-5Feyenoord e Juventus1-2Monza; ambos confirmam os placares. Sofascore também confirma Juventus13-5finalizações,3-2no alvo e seis finalizações da Juventus no2T, sem acerto no alvo. Fonte primária da integração continua Flashscore; complemento não é uma segunda auditoria integral de1.104valores.',
 'Links: https://www.sofascore.com/football/match/feyenoord-fc-groningen/bjbsjjb · https://www.fotmob.com/matches/fc-groningen-vs-feyenoord/2yg5rp · https://www.fotmob.com/matches/monza-vs-juventus/27yw8c · https://www.sofascore.com/news/juventus-1-2-monza-toure-sparks-a-late-comeback-in-turin',
 '','## Base experimental e cronologia','',
 'Base5913 preservada campo a campo.46novosIDs completos,55colunas,zero duplicações,base5959.368conferências FT=1T+2T por equipe/mercado,552somas mandante+visitante e276comparações SOT≤finalizações. Nenhum ID novo já estava na base. Previsões históricas usam apenas IDs anteriores à data de cada estudo; nenhum novo resultado foi usado para refazer previsões. A base não é declarada completa em todas as ligas entre29/11 e14/12.',
 '','## Revalidação do preliminar','',
 'O usuário informou13/12:128A54E263pendentes e14/12:31A7E22pendentes. Todas as552decisões foram reapuradas. O mapa individual dos220sinais provisórios não foi localizado nos arquivos disponíveis; por isso a variação agregada não pode ser atribuída apenas aos285antes pendentes. Pendências estatísticas finais:zero. Rastreabilidade específica dos220provisórios permanece indisponível, sem ocultar a limitação.',
 '','## Apostas reais','',
 'Não foram localizados bilhetes comprovados de13/14 nas referências consultadas. Número efetivamente apostado, odds, stake, lucro e ROI:N/D. Os estudos têm zero SELECIONAR; não contabilizar sinais bloqueados como apostas.',
 '','## Dependência e robustez','',
 'IC95% Wilson é reportado conforme solicitado e trata sinais como Bernoulli individuais; FT/1T/2T e mercados do mesmo jogo são dependentes. ROBUSTEZ_CLUSTER.csv e RANKING_IC95.csv trazem complemento por5.000reamostragens de partidas, estratificadas por dia, semente13142026. Mantêm juntos todos os sinais de cada partida. Design effect e n efetivo são aproximações descritivas; não equivalem a novas partidas independentes. Muitas comparações exploratórias, sem ajuste multiplicidade; não afirmar superioridade por ranking. Elite14/12 tem apenas10sinais em6jogos.',
 '','## Erros e aprendizagem','',
 '152erros no consolidado, incluindo43 em finalizações e46 em escanteios. AUDITORIA_ERROS.csv contém cada linha, média histórica, margem, valor real e distância da linha; PERFIS_CASOS_ERROS.csv compara produção de cada equipe, adversários e casa/fora para quatro casos críticos. A frequência10/10 não é garantia: amostra curta e antiga pode concentrar contexto que não se repete.',
 'Willem II × Den Haag:0-0,21finalizações,2no alvo e5escanteiosFT;12/12sinais erraram. Isso reúne erros correlacionados de volume no mesmo jogo, não12experimentos independentes. Bodo/Glimt × Sarpsborg:1-0,25finalizações,5no alvo e9escanteios,9erros. Parma × Fiorentina teve34finalizações, mas só5no alvo e7escanteios; alto volume de chutes não garante outros mercados. Juventus × Monza:18finalizações,5no alvo e5escanteios; no2T Juventus teve6chutes e0no alvo. São mecanismos observados e desvios amostrais; não se demonstra causa tática ou efeito de escalação para todos os jogos.',
 'Replay dos IDs congelados: todas as médias (na precisão publicada) e frequências reproduzidas,zero IDs ausentes e zero uso de dados futuros. Fredrikstad × Molde tem9históricos, não10; as12células preservam denominador9 (7/9 ou8/9), separado nos rankings. Cinco jogos por equipe não foi alcançado nesse caso; não fabricar a décima observação.',
 'Recência: defasagem medida pela equipe com histórico mais antigo entre as últimas datas dos dois times. Até21dias:99A49E/148(66,89%); mais21dias:254A103E/357(71,15%). Diferença observacional confundida por liga, mercado e adversários; não prova benefício de base antiga e não justifica liberar bloqueio. Nenhum grupo atualizado formalmente comparável existe para estimar efeito causal da atualização.',
 'Experimento retrospectivo cronológico: grade fixa BASELINE,frequência≥8,≥9,margem relativa≥10%,combinaçãofreq8+margem10.12/12é desenvolvimento;13/12validação temporal;14/12pequena confirmação. Seleção em12com cobertura mínima50% manteve o baseline: filtros de frequência retêm menos50%,margem10reduziu a taxa. A análise não foi pré-registrada antes de observar resultados; portanto não é validação prospectiva independente. Nenhuma promoção.',
 'Freq8+margem10:13/12 143A45E/188(76,06%,cobertura42,25%,162acertos perdidos e95erros evitados);14/12 20A4E/24(83,33%,cobertura40%,28acertos perdidos e8erros evitados). A taxa sobe com forte redução de cobertura; IC de diferenças por partida emCOMPARACOES_PAREADAS_CLUSTER.csv. Não escolher retrospectivamente o filtro vencedor nem alterar sinais antigos.',
 'Próximo experimento necessário: protocolo e limites fixados antes de novos jogos, coorte futura com base atualizada, avaliação por partida e custo de abstenção, comparações pareadas e odds reais quando houver. Hipóteses de seleção permanecem experimentais.',
 '','## Por partida','',tab([(r['mandante']+' × '+r['visitante'],r) for r in game if day=='CONSOLIDADO' or r['data']==day]),
 '','## Preservação e pendências residuais','',
 'Sem pendências de estatísticas ou integração para estes46jogos. Permanecem: mapa dos220provisórios,comprovação de apostas,homologação formal de recência/TS e validação prospectiva de qualquer filtro. CP18,CP19 e entregas de12/12 preservados; modelosLV4/Elite,Radar,659pessoais,Android eprodução intactos.Sem merge ou deploy.','']
 filename='RELATORIO_CONSOLIDADO_13_14_DEZ.md' if day=='CONSOLIDADO' else 'RELATORIO_FINAL_'+day.replace('-','')+'.md'
 (O/filename).write_text('\n'.join(rep),encoding='utf-8')
cp=json.load(open(O/'CHECKPOINT_FINAL.json'));cp.update(status='CONCLUIDO_DOCUMENTAL',valores_diretos=1104,valores_derivados=0,pendentes_estatisticos=0,pendencias_documentais=['MAPA_INDIVIDUAL_220_PROVISORIOS_NAO_LOCALIZADO','APOSTAS_ODDS_NAO_COMPROVADAS','RECENCIA_TS_NAO_HOMOLOGADOS','FILTROS_SEM_VALIDACAO_PROSPECTIVA'],promocao_modelos=False)
(O/'CHECKPOINT_FINAL.json').write_text(json.dumps(cp,ensure_ascii=False,indent=2))
state=json.load(open(S/'ESTADO_ATUAL.json'));state['as_of_date_brt']='2026-12-15';state['latest_postgame_13_14dec']={'id':cp['registro_id'],'status':cp['status'],'games':46,'cells':552,'signals':505,'hits':353,'errors':152,'abster':47,'nd':0,'elite_hits':51,'elite_errors':14,'path':'POSJOGO/F360-POS-20261213-14-RECUP-WORK/RELATORIO_CONSOLIDADO_13_14_DEZ.md','native_ts':False};state['latest_experimental_recovery_13_14dec']={'games':5959,'before':5913,'new':46,'max_date':'2026-12-14','columns':55,'coverage_homologated':False,'drive_folder':'https://drive.google.com/drive/folders/1-PNo9HUPxOGnFqz6hg0RjwAI0hCimr9S'};state['latest_verified_postgame_imported_to_hub']=cp['registro_id'];(O/'ESTADO_ATUAL.json').write_text(json.dumps(state,ensure_ascii=False,indent=2))
idx=rd(S/'INDICE_ATUAL.csv')
for day,num in [('2026-12-13',40),('2026-12-14',6),('2026-12-13_14',46)]:
 name='RELATORIO_CONSOLIDADO_13_14_DEZ.md' if num==46 else 'RELATORIO_FINAL_'+day.replace('-','')+'.md'
 idx.append(dict(zip(idx[0],['F360-POS-'+day.replace('-','')+'-RECUP-WORK','POSJOGO',day,'gols_finalizacoes_chutes_no_gol_escanteios_FT_1T_2T','Flashscore_visual','FINAL_DOCUMENTAL_BLOQUEADO_RECENCIA','POSJOGO/F360-POS-20261213-14-RECUP-WORK/'+name,'NAO',str(num)+'jogos;semND;semROI;semhomologacao;Wilson95_cluster;5959base'])))
wr('INDICE_REGISTROS.csv',idx)
manifest={'status':'APROVADO_ESTRUTURAL_DOCUMENTAL','before':5913,'new':46,'after':5959,'columns':55,'ids_unique':5959,'new_id_collisions':0,'previous_rows_unchanged':5913,'frozen_cells_unchanged':552,'source_values_direct':1104,'source_values_derived':0,'period_team_checks':368,'team_total_checks':552,'sot_le_shots_checks':276,'all_checks_passed':True,'chronology_violations':0,'statistics_missing':0,'sources':'Flashscore_46_visual;Sofascore_Fotmob_2checks_complementares','snapshots_before_preserved':True,'models_changed':False,'merge':False,'deploy':False,'sha256':{p.name:sha(p) for p in sorted(O.iterdir()) if p.is_file() and p.name!='MANIFESTO_VALIDACAO.json'},'source_sha256':{p.name:sha(p) for p in S.iterdir() if p.is_file()},'scripts_sha256':{p.name:sha(p) for p in P.glob('*.py')}}
(O/'MANIFESTO_VALIDACAO.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
print(json.dumps({'days':result['por_dia_metodo'],'robust':rob,'paired':paired},ensure_ascii=False))
