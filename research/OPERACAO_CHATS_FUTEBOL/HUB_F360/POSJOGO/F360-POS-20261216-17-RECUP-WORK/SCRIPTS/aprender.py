import pathlib,csv,json,statistics,datetime,collections,unicodedata
P=pathlib.Path(__file__).parent;S=P/'source';O=P/'out'
def rd(p):return list(csv.DictReader(open(p,encoding='utf-8-sig')))
def wr(n,r):
 with open(O/n,'w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(r[0]));w.writeheader();w.writerows(r)
a=rd(O/'AUDITORIA_INDIVIDUAL.csv');base=rd(S/'BASE_ORIGEM_5961_55COL.csv');by={r['id_fonte']:r for r in base};games=json.load(open(S/'AGENDA_34.json'));gm={g['key']:g for g in games};mm={'Gols':'gols','Finalizações':'finalizacoes','Chutes no gol':'chutes_no_alvo','Escanteios':'escanteios'};pm={'FT':'jogo','1T':'1t','2T':'2t'};replay=[];profiles=[]
def norm(s):return ''.join(c for c in unicodedata.normalize('NFD',s.lower().replace('ø','o')) if unicodedata.category(c)!='Mn')
for x in a:
 g=gm[x['jogo_key']];hist=[by[i] for i,d in g['historicos']];assert len(hist)==10 and len(set(i for i,d in g['historicos']))==10 and all(r['data']<g['data'] for r in hist)
 line=None if x['linha']=='N/D' else float(x['linha']);mean=None if x['media']=='N/D' else float(x['media'])
 vals=[int(r[mm[x['mercado']]+'_total_'+pm[x['periodo']]]) for r in hist]
 if line is not None:
  freq=sum(v>line for v in vals);prec=len(x['media'].split('.')[1]) if '.' in x['media'] else 0;okfreq=freq==int(x['ocorrencias']);okmean=round(statistics.mean(vals),prec)==mean
  replay.append(dict(decisao_id=x['decisao_id'],classe=x['classe_original'],ids=';'.join(i for i,d in g['historicos']),valores=';'.join(map(str,vals)),n=10,frequencia_original=x['ocorrencias'],frequencia_replay=freq,media_original=mean,media_replay=statistics.mean(vals),frequencia_confere=okfreq,media_confere=okmean,cronologia=True))
  assert okfreq and okmean,(x['decisao_id'],freq,mean,statistics.mean(vals))
 dates=[max(d for i,d in g['historicos'][:5]),max(d for i,d in g['historicos'][5:])];dt=datetime.date.fromisoformat(g['data']);gap=max((dt-datetime.date.fromisoformat(d)).days for d in dates)
 x.update(dias_defasagem_pior_equipe=gap,primeira_data_hist=min(r['data'] for r in hist),ultima_data_hist=max(r['data'] for r in hist),margem_media_linha=round(mean-line,4) if line is not None else '',distancia_real_linha=round(float(x['total_real'])-line,4) if line is not None else '',desvio_real_media=round(float(x['total_real'])-mean,4) if mean is not None else '',preliminar_individual_original='N/D_MAPA_NAO_LOCALIZADO',aposta_comprovada='NAO_LOCALIZADA')
 if x['jogo_key']=='F360-17DEC-02' and x['mercado']=='Escanteios':
  for team,ids,lado in [('Al Hilal',g['historicos'][:5],'mandante'),('Abha',g['historicos'][5:],'visitante')]:
   own=[];home=[];away=[];opps=[]
   for i,d in ids:
    r=by[i];side='mandante' if norm(r['mandante'])==norm(team) else 'visitante' if norm(r['visitante'])==norm(team) else None;assert side,(team,r)
    v=int(r['escanteios_'+side+'_'+pm[x['periodo']]]);own.append(v);(home if side=='mandante' else away).append(v);opps.append(r['visitante' if side=='mandante' else 'mandante'])
   profiles.append(dict(equipe=team,periodo=x['periodo'],ids=';'.join(i for i,d in ids),adversarios=';'.join(opps),valores=';'.join(map(str,own)),media_propria=statistics.mean(own),desvio_padrao=statistics.stdev(own),n_casa=len(home),media_casa=statistics.mean(home) if home else '',n_fora=len(away),media_fora=statistics.mean(away) if away else '',real=x['mandante_real' if lado=='mandante' else 'visitante_real'],media_total_original=x['media'],linha=x['linha'],defasagem_pior_equipe=gap))
wr('AUDITORIA_INDIVIDUAL_16_17.csv',a);wr('REPLAY_HISTORICO.csv',replay);wr('PERFIS_ESCANTEIOS_HILAL_ABHA.csv',profiles);wr('AUDITORIA_ERROS.csv',[x for x in a if x['resultado']=='ERRO' and x['classe_original']=='PREJOGO_DOCUMENTAL'])
print(json.dumps({'replay':len(replay),'prejogo':sum(x['classe']=='PREJOGO_DOCUMENTAL' for x in replay),'sim':sum(x['classe']=='SIMULACAO_TARDIA' for x in replay),'hist_gap':sorted(set(x['dias_defasagem_pior_equipe'] for x in a)),'profiles':profiles},ensure_ascii=False))
