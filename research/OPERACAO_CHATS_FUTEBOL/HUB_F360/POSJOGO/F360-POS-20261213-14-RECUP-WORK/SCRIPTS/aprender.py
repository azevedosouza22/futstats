import pathlib,csv,json,datetime,collections,statistics,math
P=pathlib.Path(__file__).parent;S=P/'source';O=P/'out'
def rd(p):return list(csv.DictReader(open(p,encoding='utf-8-sig')))
def wr(name,rows):
 with open(O/name,'w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
a=rd(O/'AUDITORIA_INDIVIDUAL.csv');base=rd(S/'BASE_ORIGEM_5913_55COL.csv');ids={x['id_fonte']:x for x in base};games=json.load(open(S/'AGENDA_34.json'));gm={g['key']:g for g in games}
mm=dict(zip(['Gols','Finalizações','Chutes no gol','Escanteios'],['gols','finalizacoes','chutes_no_alvo','escanteios']));pm={'FT':'jogo','1T':'1t','2T':'2t'}
replay=[];details=[]
for x in a:
 g=gm[x['jogo_key']];hist=[ids[i] for i,d in g['historicos'] if i in ids];missing=[i for i,d in g['historicos'] if i not in ids]
 dates=[r['data'] for r in hist];dt=datetime.date.fromisoformat(g['data'])
 aged=(dt-datetime.date.fromisoformat(min(dates))).days if dates else None;fresh=(dt-datetime.date.fromisoformat(max(dates))).days if dates else None
 line=None if x['linha']=='N/D' else float(x['linha']);mean=None if x['media']=='N/D' else float(x['media'])
 team_dates=[max(d for i,d in g['historicos'][:5]),max(d for i,d in g['historicos'][5:])];worst=max((dt-datetime.date.fromisoformat(d)).days for d in team_dates)
 x.update(dias_defasagem_pior_equipe=worst,dias_desde_mais_recente=fresh,dias_desde_mais_antigo=aged,n_historicos_encontrados=len(hist),ids_historicos_ausentes=';'.join(missing),margem_media_linha=round(mean-line,5) if line is not None else '',margem_relativa=round((mean-line)/line,5) if line else '',desvio_real_media=round(float(x['total_real'])-mean,5) if mean is not None else '',distancia_real_linha=round(float(x['total_real'])-line,5) if line is not None else '')
 vals=[int(r[mm[x['mercado']]+'_total_'+pm[x['periodo']]]) for r in hist]
 hits=sum(v>line for v in vals) if line is not None else None
 replay.append(dict(decisao_id=x['decisao_id'],n=len(hist),missing=';'.join(missing),n_declarado=x['amostra'],media_declarada=x['media'],media_reproduzida=round(statistics.mean(vals),5) if vals else '',frequencia_declarada=x['ocorrencias'],frequencia_reproduzida=hits if hits is not None else '',delta_media=round(statistics.mean(vals)-mean,5) if mean is not None and vals else '',media_arredondada_confere=abs(round(statistics.mean(vals),len(x['media'].split('.')[1]) if '.' in x['media'] else 0)-mean)<.00001 if mean is not None and vals else '',frequencia_confere=hits==int(x['ocorrencias']) if hits is not None else '',cronologia_valida=all(d<g['data'] for d in dates),duplicados_hist=len(g['historicos'])-len(set(i for i,d in g['historicos']))))
 if x['resultado']=='ERRO':details.append(x)
wr('AUDITORIA_INDIVIDUAL.csv',a);wr('AUDITORIA_ERROS.csv',details);wr('REPLAY_AMOSTRAS_CONGELADAS.csv',replay)
# Experimental comparison: fixed candidate grid, evaluated chronologically, no production change.
dev=rd(pathlib.Path('recuperacao12/out/AUDITORIA_408_FINAL.csv'))
def enrich12(x):
 line=None if x['linha']=='N/D' else float(x['linha']);mean=None if x['media']=='N/D' else float(x['media'])
 return x|{'margem_relativa':(mean-line)/line if line else None}
dev=[enrich12(x) for x in dev if x['resultado'] in ['ACERTO','ERRO']]
tests={'BASELINE':lambda x:True,'FREQ_8_10':lambda x:int(x['ocorrencias'])>=8,'FREQ_9_10':lambda x:int(x['ocorrencias'])>=9,'MARGEM_REL_10PCT':lambda x:float(x['margem_relativa'])>=.1,'FREQ8_MARGEM10':lambda x:int(x['ocorrencias'])>=8 and float(x['margem_relativa'])>=.1}
exp=[]
for day,rows in [('2026-12-12',dev),('2026-12-13',[x for x in a if x['data_prevista']=='2026-12-13' and x['resultado'] in ['ACERTO','ERRO']]),('2026-12-14',[x for x in a if x['data_prevista']=='2026-12-14' and x['resultado'] in ['ACERTO','ERRO']])]:
 for name,fn in tests.items():
  r=[x for x in rows if fn(x)];h=sum(x['resultado']=='ACERTO' for x in r);e=len(r)-h
  exp.append(dict(data=day,candidato=name,n=len(r),acertos=h,erros=e,taxa_pct=round(100*h/len(r),4) if r else None,cobertura_pct=round(100*len(r)/len(rows),4),acertos_perdidos=sum(x['resultado']=='ACERTO' for x in rows)-h,erros_evitados=sum(x['resultado']=='ERRO' for x in rows)-e))
eligible=[x for x in exp if x['data']=='2026-12-12' and x['cobertura_pct']>=50]
chosen=max(eligible,key=lambda x:(x['taxa_pct'],x['n']))['candidato']
wr('EXPERIMENTOS_CRONOLOGICOS.csv',exp)
# Pre-specified descriptive stale-base groups; no causal claims.
rec=[]
for label,fn in [('ATE_21_DIAS',lambda x:x['dias_defasagem_pior_equipe']<=21),('MAIS_21_DIAS',lambda x:x['dias_defasagem_pior_equipe']>21),('N_HIST_MENOR_10',lambda x:x['n_historicos_encontrados']<10)]:
 r=[x for x in a if x['resultado'] in ['ACERTO','ERRO'] and fn(x)];h=sum(x['resultado']=='ACERTO' for x in r);rec.append(dict(grupo=label,n=len(r),acertos=h,erros=len(r)-h,taxa_pct=round(100*h/len(r),4) if r else None,jogos=len(set(x['jogo_key'] for x in r))))
wr('RECENCIA_DIAGNOSTICO.csv',rec)
summary={'chosen_on_12dec':chosen,'rule_selection':'max taxa12dez, cobertura minima50%, desempate maiorn; grade fixa exploratoria','temporal_status':'RETROSPECTIVO_DOCUMENTAL_NAO_PREREGISTRADO;13validacao14confirmacao_pequena;nao_libera_producao','replay_cells':len(replay),'replay_missing_cells':sum(bool(x['missing']) for x in replay),'replay_sample_n_below10_cells':sum(x['n']<10 for x in replay),'replay_mean_mismatches':sum(x['media_arredondada_confere'] is False for x in replay),'replay_frequency_mismatches':sum(x['frequencia_confere'] is False for x in replay),'future_leaks':sum(not x['cronologia_valida'] for x in replay),'recency':rec,'experiments':exp}
(O/'APRENDIZAGEM_RESULTADOS.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2));print(json.dumps(summary,ensure_ascii=False))
