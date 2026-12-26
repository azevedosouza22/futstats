from pathlib import Path
import csv,json,collections,math,unicodedata
import numpy as np
P=Path(__file__).parent
def read(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
def write(fn,rr):
 if not rr:return
 fields=list(dict.fromkeys(k for r in rr for k in r))
 with (P/fn).open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fields);w.writeheader();w.writerows(rr)
def wil(a,n):
 if not n:return(None,None)
 z=1.959963984540054;p=a/n;d=1+z*z/n;c=(p+z*z/(2*n))/d;e=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d;return(max(0,c-e),min(1,c+e))
allrows=read(P/'AUDITORIA_INDIVIDUAL_SINAIS.csv');hist=[r for r in allrows if r['populacao']=='RETROSPECTIVO'];lookup={(r['id'],r['mercado'],r['periodo']):r for r in hist};docs=[r for r in allrows if r['populacao']=='DOCUMENTAL'];under=[]
for r in docs:
 if r['direcao']!='Under':continue
 h=lookup[(r['id'],r['mercado'],r['periodo'])];mean=float(h['media']);sd=float(h['volatilidade']);real=float(r['real']);under.append(dict(id=r['id'],liga=r['liga'],mercado=r['mercado'],periodo=r['periodo'],linha=r['linha'],frequencia=r['frequencia'],resultado=r['resultado'],real=real,media_reconstruida=mean,sd_reconstruido=sd,z_reconstruido=(real-mean)/sd if sd else None,acima_max_historico=real>float(h['historico_max']),maior2sd=(real-mean)/sd>2 if sd else False,fonte_amostra='IDs anterioresa20/12 do replay;nao media original documentada'))
write('UNDER_DOCUMENTAL_EXTREMOS.csv',under)
cs=collections.Counter((r['resultado'],r['maior2sd']) for r in under);print('Under extremos z>2',dict(cs))
# Comparable Over/Under support in actual selected documentary signals.
ev=[r for r in docs if r['resultado'] in ['ACERTO','ERRO']];support=collections.defaultdict(set)
for r in ev:support[(r['liga'],r['mercado'],r['periodo'],r['linha'])].add(r['direcao'])
common=[k for k,v in support.items() if v=={'Over','Under'}]
# Seasonal combinations, no model rerun or changed lines.
groups=collections.defaultdict(list)
for r in hist:
 if r['resultado'] in ['ACERTO','ERRO']:groups[(r['liga'],r['mercado'],r['periodo'],r['temporada'])].append(r)
season=[];gg=collections.defaultdict(list)
for kk,rr in groups.items():
 a=sum(r['resultado']=='ACERTO' for r in rr);n=len(rr);g=len({r['id'] for r in rr});lo,hi=wil(a,n);row=dict(liga=kk[0],mercado=kk[1],periodo=kk[2],temporada=kk[3],lado='Over',partidas=g,sinais=n,acertos=a,erros=n-a,taxa=a/n,ic95_inf=lo,ic95_sup=hi);season.append(row);gg[kk[:3]].append(row)
write('ESTABILIDADE_POR_TEMPORADA.csv',season);stable=[]
for key,rr in gg.items():
 usable=[r for r in rr if r['partidas']>=30];stable.append(dict(liga=key[0],mercado=key[1],periodo=key[2],lado='Over',temporadas=len(rr),temporadas_30partidas=len(usable),partidas=sum(r['partidas'] for r in rr),sinais=sum(r['sinais'] for r in rr),amplitude_taxas=max(r['taxa'] for r in usable)-min(r['taxa'] for r in usable) if len(usable)>=2 else None,pior_limite_inferior=min(r['ic95_inf'] for r in usable) if usable else None,status='COMPARAVEL_ENTRE_TEMPORADAS' if len(usable)>=2 else 'ESTABILIDADE_ND_SEM2TEMPORADAS_30JOGOS'))
stable.sort(key=lambda r:(r['status']!='COMPARAVEL_ENTRE_TEMPORADAS',r['amplitude_taxas'] if r['amplitude_taxas'] is not None else 2,-r['sinais']));write('RANKING_ESTABILIDADE.csv',stable)
# Descriptive league maps; do not drop small samples.
ranks=read(P/'RANKINGS_COMPLETOS.csv');maps=[]
for lg in sorted({r['liga'] for r in hist}):
 rr=[r for r in ranks if r['coorte']=='RETROSPECTIVO_TOTAL' and r['dimensao']=='LIGA_MERCADO_PERIODO' and r.get('liga')==lg and r['lado']=='Over' and int(r['sinais'])>0]
 if rr:
  best=max(rr,key=lambda r:float(r['ic95_inf']));worst=min(rr,key=lambda r:float(r['taxa_acerto']));maps.append(dict(liga=lg,melhor_over=best['mercado']+' '+best['periodo'],taxa_over=best['taxa_acerto'],over_n=best['sinais'],over_partidas=best['partidas'],over_wilson_inf=best['ic95_inf'],over_wilson_sup=best['ic95_sup'],melhor_under='N/D_REGRA_AUSENTE',taxa_under=None,pior_combinacao=worst['mercado']+' '+worst['periodo'],pior_taxa_erro=worst['taxa_erro'],pior_n=worst['sinais'],pior_partidas=worst['partidas'],temporadas=';'.join(sorted({r['temporada'] for r in hist if r['liga']==lg}))))
 else:maps.append(dict(liga=lg,melhor_over='N/D_HISTORICO_INSUFICIENTE',taxa_over=None,melhor_under='N/D_REGRA_AUSENTE',taxa_under=None,pior_combinacao='N/D',pior_taxa_erro=None,temporadas='N/D'))
write('MAPA_POR_LIGA.csv',maps)
# Selection calibration descriptive, not probabilities.
cal=[]
for r in ranks:
 if r['dimensao']=='FREQUENCIA' and r['frequencia']!='SEM_SINAL' and int(r['sinais']):
  a,b=r['frequencia'].split('/');x=dict(r);x['frequencia_historica']=int(a)/int(b);x['diferenca_posterior_menos_frequencia']=float(r['taxa_acerto'])-int(a)/int(b);cal.append(x)
write('FREQUENCIA_VS_RESULTADO.csv',cal)
oper=[dict(populacao='SINAIS_RETROSPECTIVOS',linhas='49574linhas teoricas',disponibilidade_casa='NAO_COMPROVADA',odds='N/D',apostas='NAO_PRESUMIR'),dict(populacao='DOCUMENTAL12_20',linhas='1372sinais',disponibilidade_casa='NAO_COMPROVADA_NESTA_FONTE',odds='N/D',apostas='NAO_PRESUMIR'),dict(populacao='APOSTA_DOCUMENTADA26NOV',linhas='Gols1TOver0.5SPFC-Remo',disponibilidade_casa='DOCUMENTADA_POR_BILHETE_RELATADO',odds=1.82,apostas='1unidade;retorno1.82;lucro0.82;fora das metricas retrospectivas/documentais12_20'),dict(populacao='MULTIPLA26NOV',linhas='SelecoesN/D',disponibilidade_casa='BILHETE_INCOMPLETO',odds='N/D',apostas='Derrota;valorN/D;ROI_dia_N/D')]
write('VIABILIDADE_OPERACIONAL.csv',oper)
info=dict(Under_documentais=45,Under_dias=1,Under_jogos=len({r['id'] for r in under}),under_erros=sum(r['resultado']=='ERRO' for r in under),erros_under_acima2sd=sum(r['resultado']=='ERRO' and r['maior2sd'] for r in under),erros_under_acima_max=sum(r['resultado']=='ERRO' and r['acima_max_historico'] for r in under),suporte_comum_liga_mercado_periodo_linha_Over_Under=len(common),comum=common,episodio_brighton='cinco errosUnder;uma partida;nao causalidade',prova_temporal_git_19='267sinais;commitb96751f17cd7e4c2283063924b316c8c642dc106 anterioraosjogos;subconjunto documental;sem homologacao nativa;nao somar como nova populacao',nativo_homologado=0)
(P/'DIAGNOSTICO_SUPLEMENTAR.json').write_text(json.dumps(info,ensure_ascii=False,indent=2));print(json.dumps(info,ensure_ascii=False,indent=2))
