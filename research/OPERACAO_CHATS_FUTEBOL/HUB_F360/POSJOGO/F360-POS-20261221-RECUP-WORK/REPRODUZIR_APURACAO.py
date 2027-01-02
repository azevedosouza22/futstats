# IDs originais substituídos por SHA256; não contém motor de previsão.
import csv,json,hashlib,io,math,re
from pathlib import Path
from collections import Counter,defaultdict
from decimal import Decimal as D
from datetime import datetime,timezone
import numpy as np

ROOT=Path(__file__).resolve().parent; OUT=ROOT/'PUBLICACAO';OUT.mkdir(exist_ok=True)
PRIVATE=ROOT/'PRIVADO';PRIVATE.mkdir(exist_ok=True)
NOW=datetime.now(timezone.utc).isoformat();SEED=20261221
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def writecsv(name,rows):
 p=OUT/name
 if not rows:return
 with p.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def dump(name,obj): (OUT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
def wilson(a,e):
 n=a+e
 if not n:return [None,None]
 z=1.959963984540054;p=a/n;d=1+z*z/n;c=(p+z*z/(2*n))/d;h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
 return [c-h,c+h]
def bootstrap(rows):
 groups=defaultdict(lambda:[0,0])
 for r in rows:
  if r['resultado'] in ['ACERTO','ERRO']:groups[r['id_partida']][r['resultado']=='ERRO']+=1
 if len(groups)<2:return [None,None]
 x=np.array(list(groups.values()));rng=np.random.default_rng(SEED);draw=x[rng.integers(0,len(x),size=(10000,len(x)))].sum(axis=1)
 return np.quantile(draw[:,0]/draw.sum(axis=1),[.025,.975]).tolist()
games=[]
for p in sorted((ROOT/'COLETAS').glob('LOTE*.json')):games+=json.loads(p.read_text())['games']
order=['06fzAZ4k','6PC1D8Bs','KrLFrrfB','Obl3Y6om','0MAoGPVI','nuQVhdGN','rZkUU8L0']
games=sorted(games,key=lambda g:order.index(g['id']))
assert len(games)==7
matrix=[
['O1.5/7','O0.5/8','O0.5/8','*O20.5/9','*O8.5/9','*O9.5/10','A','*O2.5/9','*O2.5/9','O6.5/7','*O2.5/9','O2.5/8'],
['*O1.5/10','*O0.5/9','*O0.5/9','O20.5/7','U15.5/8','*O9.5/10','*O6.5/9','O2.5/8','*O2.5/9','O6.5/8','*O2.5/9','O2.5/8'],
['O1.5/7','O0.5/8','U2.5/8','*O20.5/9','*O8.5/10','*U17.5/9','*O6.5/9','*O2.5/9','*U6.5/9','*U11.5/9','A','O2.5/8'],
['O1.5/8','A','*O0.5/10','U29.5/8','U15.5/8','O9.5/8','O6.5/8','*U5.5/9','*O2.5/9','O6.5/8','A','*O2.5/10'],
['O1.5/8','A','*O0.5/10','*U29.5/9','*O8.5/9','*U17.5/10','U10.5/8','*U5.5/10','*O2.5/9','*U11.5/10','O2.5/7','U6.5/7'],
['O1.5/8','A','O0.5/8','*O20.5/9','*O8.5/9','*O9.5/10','*O6.5/9','*O2.5/9','*O2.5/10','O6.5/8','O2.5/8','*O2.5/10'],
['*O1.5/9','O0.5/7','*U2.5/9','*O20.5/9','*O8.5/9','*O9.5/9','O6.5/7','*O2.5/9','U6.5/8','*O6.5/9','*O2.5/10','*O2.5/10']]
keys=['gols','finalizacoes','alvo','escanteios'];labels=['Gols','Finalizações','Chutes no gol','Escanteios'];periods=['FT90','1T','2T']
audit=[];stats=[]
for g,mat in zip(games,matrix):
 for k in keys:
  assert all(g[k][0][t]==g[k][1][t]+g[k][2][t] for t in range(2)),g
  assert all(isinstance(v,int) and v>=0 for pp in g[k] for v in pp)
 for p in range(3):assert all(g['alvo'][p][t]<=g['finalizacoes'][p][t] for t in range(2))
 for j,cell in enumerate(mat):
  mi,pi=divmod(j,3);m=None if cell=='A' else re.fullmatch(r'(\*)?([OU])([0-9.]+)/([0-9]+)',cell)
  side='N/D' if m is None else ('Over' if m[2]=='O' else 'Under');line=None if m is None else float(m[3]);real=sum(g[keys[mi]][pi])
  result='ABSTER' if m is None else ('ACERTO' if ((real>line) if side=='Over' else (real<line)) else ('VOID' if real==line else 'ERRO'))
  audit.append(dict(id_sinal=f'F360-21-{g["id"]}-{keys[mi]}-{periods[pi]}',id_partida=g['id'],liga=g['league'],temporada='2026/27',mandante=g['home'],visitante=g['away'],data='2026-12-21',hora_brt=g['time_brt'],mercado=labels[mi],periodo=periods[pi],texto_original=cell,lado=side,linha=line if line is not None else '',frequencia=f'{m[4]}/10' if m else '',media_historica='N/D',metodo='N/D_ABSTER' if m is None else ('ELITE' if m[1] else 'LV4_CONVENCIONAL'),resultado_observado=real,resultado=result,margem_favoravel='' if m is None else (real-line if side=='Over' else line-real),preliminar_individual='N/D_MAPA_NAO_RECUPERADO',fonte_matriz='EXTRATO_RECUPERADO_CHAT_LV4_ELITE_21DEZ_0254UTC',classe_documental='EXTRATO_SEM_EXPORTACAO_NATIVA_NAO_HOMOLOGADO',metodologia_under='DOCUMENTAL_NAO_REPRODUZIVEL_CLASSE_C' if side=='Under' else 'N/D_VERSAO_ORIGINAL',base_prejogo='RELATO_ATE19DEZ_HASH_NAO_COMPROVADO',defasagem='N/D_POR_EQUIPE',fonte_resultado=g['source'],leitura='DIRETA',consulta_utc=NOW,aposta_vinculada='NAO_COMPROVADA',coorte_prospectiva=False))
 for mi,k in enumerate(keys):
  for pi,period in enumerate(periods):
   for t,team in enumerate([g['home'],g['away']]):stats.append(dict(id_partida=g['id'],equipe=team,mercado=labels[mi],periodo=period,valor=g[k][pi][t],fonte=g['source'],leitura='DIRETA',formula='N/A',consulta_registrada_utc=NOW,observacao='Horário do registro do lote; instante de cada clique não instrumentado'))
assert len(stats)==168 and len(audit)==84
writecsv('AUDITORIA_INDIVIDUAL_SINAIS.csv',audit);writecsv('MATRIZES_ORIGINAIS_RECUPERADAS.csv',audit);writecsv('ESTATISTICAS_168_VALORES.csv',stats)
def rank(rows,dims):
 groups=defaultdict(list)
 for r in rows:groups[tuple(str(r[d]) for d in dims)].append(r)
 out=[]
 for key,rs in groups.items():
  c=Counter(r['resultado'] for r in rs);a,e=c['ACERTO'],c['ERRO'];n=a+e;ci=wilson(a,e);bc=bootstrap(rs);ng=len(set(r['id_partida'] for r in rs if r['resultado'] in ['ACERTO','ERRO']))
  out.append(dict(segmentacao=' × '.join(dims),segmento=' | '.join(key),partidas=ng,celulas=len(rs),sinais_avaliados=n,acertos=a,erros=e,taxa=a/n if n else None,taxa_erro=e/n if n else None,ic95_inf=ci[0],ic95_sup=ci[1],ic_partida_inf=bc[0],ic_partida_sup=bc[1],abster=c['ABSTER'],nd=c['N/D'],void=c['VOID'],pendencias=0,amostra='PEQUENA_<30_PARTIDAS',bootstrap_n=10000 if ng>1 else 0,seed=SEED,cobertura=n/len(rs)))
 return sorted(out,key=lambda r:-(r['taxa'] if r['taxa'] is not None else -1))
dims=[['metodo'],['lado'],['liga'],['mercado'],['periodo'],['linha'],['frequencia'],['liga','mercado'],['liga','mercado','periodo'],['metodo','lado'],['mercado','lado']]
rankings=sum([rank(audit,d) for d in dims],[]);writecsv('RANKING_COMPLETO_IC95.csv',rankings)
summary=rank(audit,[])[0];summary['por_metodo']=rank(audit,['metodo']);summary['por_lado']=rank(audit,['lado']);summary['por_jogo']=rank(audit,['mandante','visitante']);summary['por_mercado']=rank(audit,['mercado']);summary['por_periodo']=rank(audit,['periodo'])
# Immutable original bytes, append exactly seven newly validated IDs.
base=ROOT/'FONTES/BASE_6013_ORIGINAL.csv';raw=base.read_bytes();assert sha(base)=='93e1832730ce95776057817fe898e5e376415eb9c43871e2159376327e93763b'
reader=csv.DictReader(io.StringIO(raw.decode('utf-8-sig')));header=reader.fieldnames;old=list(reader);assert len(header)==55 and len(old)==6013
ids={r['id_fonte'] for r in old};composites={(r['data'],r['mandante'].casefold(),r['visitante'].casefold()) for r in old};new=[]
for g in sorted(games,key=lambda g:g['time_brt']):
 assert g['id'] not in ids
 assert ('2026-12-21',g['home'].casefold(),g['away'].casefold()) not in composites
 r=dict.fromkeys(header,'');r.update(id_fonte=g['id'],tipo_amostra='BASE_EXPERIMENTAL_F360_PESQUISA',equipe_amostra='N/D',competicao=g['league']+' 2026/27',data='2026-12-21',data_titulo_fonte='2026-12-21',hora_exibida_fonte=g['time_brt'],fuso_horario_fonte='America/Sao_Paulo',divergencia_data='nao',mandante=g['home'],visitante=g['away'])
 for ki,k in enumerate(keys):
  prefix=['gols','finalizacoes','chutes_no_alvo','escanteios'][ki]
  for pi,suf in enumerate(['jogo','1t','2t']):
   for t,part in enumerate(['mandante','visitante']):r[f'{prefix}_{part}_{suf}']=g[k][pi][t]
   r[f'{prefix}_total_{suf}']=sum(g[k][pi])
 r.update(fonte='Flashscore leitura visual direta FT90/1T/2T',url_fonte=g['source'],url_fonte_1t=g['source'],url_fonte_2t=g['source'],url_fonte_gols_por_tempo=g['source'],sofascore_status='NAO_NECESSARIO',observacoes='24 valores diretos; sem prorrogação; lotes preservados; coleta 22/12/2026; sem promoção operacional')
 assert len(r)==55;new.append(r)
s=io.StringIO(newline='');w=csv.DictWriter(s,header,lineterminator='\n');w.writeheader();w.writerows(new);increment=s.getvalue();(OUT/'INCREMENTAL_21DEZ_55COL.csv').write_text(increment,encoding='utf-8-sig')
append=increment.split('\n',1)[1].encode();assert raw.endswith(b'\n');(OUT/'BASE_EXPERIMENTAL_ATUALIZADA_55COL.csv').write_bytes(raw+append)
assert (OUT/'BASE_EXPERIMENTAL_ATUALIZADA_55COL.csv').read_bytes().startswith(raw)
assert len(list(csv.reader(io.StringIO((raw+append).decode('utf-8-sig')))))==6021
# Saudi documentary versions: final date's matrix is canonical, both outcomes retained.
orig19=list(csv.DictReader((ROOT/'FONTES/PREVISOES_19_CONGELADAS.csv').open(encoding='utf-8-sig')))
recon=[]
for r in orig19:
 if r['mandante'] not in ['Al Riyadh','Al-Ittihad']:continue
 target=next(g for g in games if g['home']==r['mandante']);period='FT90' if r['periodo']=='FT' else r['periodo'];nm={'Chutes no alvo':'Chutes no gol','Finalizacoes':'Finalizações'}.get(r['mercado'],r['mercado'])
 match=next((a for a in audit if a['id_partida']==target['id'] and a['periodo']==period and a['mercado']==nm),None)
 assert match,(r['mercado'],period)
 line=float(r['linha']) if r['linha'] else None;side=r['direcao'];real=match['resultado_observado'];result='ABSTER' if line is None else ('ACERTO' if (real>line if side.lower()=='over' else real<line) else ('VOID' if real==line else 'ERRO'))
 recon.append(dict(id_partida=target['id'],mandante=r['mandante'],mercado=nm,periodo=period,texto19=r['texto_congelado'],metodo19=r['metodo'],frequencia19=r['frequencia'],media19=r['media_historica'],ultima_hist_mandante=r['ultima_hist_mandante'],ultima_hist_visitante=r['ultima_hist_visitante'],resultado19=result,texto21=match['texto_original'],metodo21=match['metodo'],frequencia21=match['frequencia'],resultado21=match['resultado'],real=real,comparacao='REPETIDA' if line==match['linha'] and side.lower()==match['lado'].lower() and r['metodo']==match['metodo'] else 'DIVERGENTE',regra_principal='21DEZ_ULTIMA_VERSAO_DOCUMENTAL;19DEZ_SUPLEMENTAR_SEM_DUPLA_CONTAGEM',validade_temporal='NAO_HOMOLOGADA_SEM_EXPORTACAO_NATIVA',id19=r['decisao_id']))
assert len(recon)==24;writecsv('CONCILIACAO_ADIADOS_SAUDITAS.csv',recon)
writecsv('AUDITORIA_DIVERGENCIAS_FLASHSCORE.csv',[dict(partida='Al Riyadh × Al Hilal',id_partida='06fzAZ4k',mercado='Finalizações FT90',flashscore_mandante=5,flashscore_visitante=30,total_flashscore=35,bloqueadas=6,total_sem_bloqueadas=29,outro_provedor_relato=27,provedor_url='N/D_NAO_IDENTIFICADO',diagnostico='35-6=29; hipótese de excluir bloqueadas não explica 27',aposta='Under29.5',liquidacao='PERDIDA',fonte=games[0]['source'])])
# Financial ledger transcribed from displayed amounts, not recomputed from rounded odds.
spec=[
('046602e85caad0982e13736136c09d9cda7a96c158f6bf69378d2dc7c352dac3','19:10',4,'Vencedor','FT90','Porto',1.80,5,9.00,'GANHA',455),('37a0c1c39b2c3a39727fc79ab0d2c32aafc6f0638960f93564fd516082517c28','19:09',4,'Handicap','FT90','Porto -0.5',1.81,5,9.09,'GANHA',455),('9ea7dfb9dfc7d2b66753b709983782a918dcdbccf5a69a17c141958a6c12f614','19:39',5,'Gols totais','FT90','Over2.5',1.62,5,0,'PERDIDA',455),('1bcd8eb9ad462b6dabf7bcbc48ee95292c9f2553fef4e97f6322fc734bf232f1','18:16',4,'Handicap','FT90','Porto -1',1.60,5,5,'DEVOLVIDA',455),('d4f4831e943bb62cb8d2540e7516a920237992da74d9324c75490d52d008e7a5','18:15',4,'Handicap','1T','Porto -0.5',2.60,5,13,'GANHA',455),('4b2f1094683a65eda21fba533764df3febe67b416693d425fed4941411b376c6','17:59',4,'Gols da equipe','1T','Porto Over0.5',1.61,5,8.05,'GANHA',455),
('195a211faa18cd669289c0bb7d92788aaf92fbcc193738ce152d2b90b7c62e10','17:51',4,'1X2','1T','Porto',1.78,5,8.92,'GANHA',456),('18d7b1e5229c80788e06b934e14ab8562289b8f24db2910f079298b73e1f5811','17:49',4,'Handicap','1T','Porto -1',2.95,5,14.75,'GANHA',456),('9fd76de28042e35880accf3de347939486e486f3222ace77c1333e9db5c201ea','17:49',4,'Handicap','1T','Porto -0.5',1.78,5,8.92,'GANHA',456),('5feff37a4cbb6455906a9944a183be2fbaa65a9f5697fd112a015c05651e5c59','17:25',6,'Gols totais','1T','Over1.5',1.73,5,0,'PERDIDA',456),('0ba3df719b12d194da9bafdebe95f0f3b94291a7f8bf7a4743ee3afd9ae84f4a','17:24',5,'Gols totais','1T','Over1.5',1.77,5,8.88,'GANHA',456),('3c23df77cfa9fcee1c70fa3f345492bb548bc8bc9fb0d11bd52915c3fb83ccbc','15:41',1,'Gols totais','FT90','Over5.5',1.88,5,9.40,'GANHA',456),
('ffed73a246cacf23f28269b8f6a560638beb0d7baa8d57a15121baa9c73542c8','14:32',7,'Handicap','1T','Ham-Kam -0.5',3.37,5,16.87,'GANHA',457),('e1d3d8750abd614d98585e5e246a1649c19ce9f3ed2d136be0fc1eba90bec68e','14:31',7,'Gols totais','1T','Over0.5',2.17,5,10.88,'GANHA',457),('a344b4429ae22c88166b393886c864a185b9aa91b7417859521dc68c55d4a31b','12:10',0,'Gols da equipe','1T','Al Hilal Over0.5',1.66,5,8.33,'GANHA',457),('2db5e1911d6857583adea6403293c4cb4e72ce7675799b7f8208e15a7b225db2','12:05',0,'Handicap','1T','Al Hilal -0.5',1.64,5,8.23,'GANHA',457),('220ee5794a4e908be850425c974ff2bfa25a133a4e530cae8cdf58f1ea55f879','12:05',0,'1X2','1T','Al Hilal',1.63,5,8.15,'GANHA',457),('15be0e8a94848dbe2f60212dcb677212497db940bbd9ff7889b2f491b05bf60a','11:42',0,'Finalizações totais','FT90','Under29.5',1.69,1,0,'PERDIDA',457)]
bets=[];priv=[]
for i,(bid,time,gi,market,period,selection,odd,stake,ret,status,source) in enumerate(spec,1):
 g=games[gi] if gi<7 else dict(home='Ham-Kam',away='Kongsvinger',league='N/D_COMPETICAO_NAO_COMPROVADA',id='N/D')
 row=dict(id_local=f'BR365-21-{i:02}',id_bilhete_sha256=bid,data_exibida='21/12',ano_contextual=2026,hora_exibida=time,fuso='N/D_NAO_COMPROVADO',casa='BR365',partida=g['home']+' × '+g['away'],id_flashscore=g['id'],liga=g['league'],mercado=market,periodo=period,selecao=selection,odd_exibida=odd,apostado=f'{D(str(stake)):.2f}',retorno_creditado=f'{D(str(ret)):.2f}',resultado=status,lucro=f'{D(str(ret))-D(str(stake)):.2f}',fonte=f'1000077{source}.webp',vinculo_f360='NAO_COMPROVADO',categoria='D_APOSTA_SEM_VINCULO_COMPROVADO'+(';F_MERCADO_EXTERNO' if market in ['Handicap','Vencedor','1X2','Gols da equipe'] else ''),prejogo_ao_vivo='N/D_FUSO_E_INICIO_EFETIVO_NAO_COMPROVADOS')
 bets.append(row);priv.append(dict(row,id_bilhete=bid))
(OUT/'BILHETES_BR365_21DEZ2026.jsonl').write_text('\n'.join(json.dumps(x,ensure_ascii=False) for x in bets)+'\n',encoding='utf-8')
(PRIVATE/'BILHETES_BR365_ORIGINAIS_PRIVADO.jsonl').write_text('\n'.join(json.dumps(x,ensure_ascii=False) for x in priv)+'\n',encoding='utf-8')
writecsv('BILHETES_BR365_21DEZ2026.csv',bets)
stake=sum(D(b['apostado']) for b in bets);ret=sum(D(b['retorno_creditado']) for b in bets);profit=ret-stake
assert (stake,ret,profit)==(D('86'),D('147.47'),D('61.47'))
finance=dict(bilhetes=18,ganhas=14,perdidas=3,devolvidas=1,partidas=6,taxa=14/17,ic95=wilson(14,3),apostado=str(stake),retorno=str(ret),lucro=str(profit),roi=float(profit/stake),roi_sem_devolucao=float(profit/(stake-D('5'))),vinculo_f360_comprovado=0,nota='IC Wilson por bilhete não corrige dependência; seis partidas e forte concentração, evidência pequena; nenhum ROI atribuído ao modelo')
franks=[]
for d in ['periodo','mercado','liga','partida','faixa_odds','tipo_selecao','prejogo_ao_vivo']:
 groups=defaultdict(list)
 for b in bets:
  key=('1.50–1.99' if b['odd_exibida']<2 else '2.00–2.99' if b['odd_exibida']<3 else '3.00+') if d=='faixa_odds' else b['mercado'] if d=='tipo_selecao' else b[d]
  groups[key].append(b)
 for key,rs in groups.items():
  s=sum(D(b['apostado']) for b in rs);r=sum(D(b['retorno_creditado']) for b in rs);c=Counter(b['resultado'] for b in rs)
  franks.append(dict(segmentacao=d,segmento=key,bilhetes=len(rs),partidas=len(set(b['partida'] for b in rs)),ganhas=c['GANHA'],perdidas=c['PERDIDA'],devolvidas=c['DEVOLVIDA'],apostado=str(s),retorno=str(r),lucro=str(r-s),roi=float((r-s)/s)))
writecsv('RANKINGS_FINANCEIROS.csv',franks)
pending=[dict(id='DOC01',status='PENDENTE DOCUMENTAL',descricao='Exportação nativa da conversa21/12 e prova autenticada do horário; matrizes recuperadas por extratos',impacto='Não homologar prospectiva nem fechamento documental integral'),dict(id='DOC02',status='PENDENTE DOCUMENTAL',descricao='Mapa individual dos38 sinais preliminares não recuperado',impacto='Todos78 reapurados; impossível provar quais38 ou contar divergências individuais contra preliminar'),dict(id='DOC03',status='N/D',descricao='Médias, versão do motor, hash da base pré-jogo e histórico por equipe indisponíveis nos extratos',impacto='Defasagem e causas dos erros não identificáveis'),dict(id='FONTE01',status='PENDENTE DOCUMENTAL',descricao='Provedor que informou27 finalizações não identificado por URL/data',impacto='Divergência35vs27 não explicada;35menos6bloqueadas=29'),dict(id='FIN01',status='N/D',descricao='Fuso dos comprovantes e início efetivo não autenticados',impacto='Pré-jogo versus ao vivo N/D; horários não bastam'),dict(id='FIN02',status='N/D',descricao='Vínculo individual das18 apostas com a origem F360 não comprovado',impacto='Lucro não atribuído ao LV4/Elite'),dict(id='BASE01',status='EXCLUIDO',descricao='Ham-Kam × Kongsvinger sem ID/temporada/24valores validados no escopo desta execução',impacto='Somente financeiro; não integrado'),dict(id='UNDER',status='BLOQUEIO PRESERVADO',descricao='Classe C do seletor Under',impacto='Nenhuma regra substituta; sinais documentais apenas')]
writecsv('CONTROLE_PENDENCIAS_DOCUMENTAIS.csv',pending)
consolidated=dict(acertos=1012+summary['acertos'],erros=360+summary['erros'],sinais=1372+summary['sinais_avaliados'],exclui_18=True,simulacao17_excluida=True,sauditas19_suplementares=True,prospectiva=False)
consolidated['taxa']=consolidated['acertos']/consolidated['sinais'];consolidated['ic95']=wilson(consolidated['acertos'],consolidated['erros'])
result=dict(status='ESTATISTICAS_COMPLETAS;DOCUMENTAL_CONDICIONADO_COM_LACUNAS_MATERIAIS',consulta_registro_utc=NOW,partidas=7,valores_diretos=168,valores_derivados=0,pendencias_estatisticas_resolvidas=40,pendencias_estatisticas_restantes=0,mapa_38_individuais=False,matrizes=84,origem_matrizes='EXTRATOS_CONVERSA_NAO_EXPORTACAO_NATIVA',resumo=summary,financeiro=finance,consolidado=consolidated,base_inicial=6013,novas=7,base_final=6020,base_original_sha256=sha(base),base_final_sha256=sha(OUT/'BASE_EXPERIMENTAL_ATUALIZADA_55COL.csv'),prefixo_original_preservado=True,modelos_alterados=False,protocolo_prospectivo_alterado=False,coorte_sinais_adicionados=0,recencia_bloqueada=True,bootstrap_seed=SEED,bootstrap_replicas=10000,limitacoes=pending)
dump('RESULTADOS.json',result)
dump('CHECKPOINTS.json',{f'CP{i:02}':{'status':('CONCLUIDO_COM_LIMITACAO_DOCUMENTAL' if i in [1,3,4,9] else 'CONCLUIDO' if i<10 else 'AGUARDANDO_PUBLICACAO_E_VERIFICACAO'),'atualizado_utc':NOW} for i in range(1,12)})
print(json.dumps({'resumo':summary,'financeiro':finance,'consolidado':consolidated,'base_final':6020},ensure_ascii=False,indent=2))
