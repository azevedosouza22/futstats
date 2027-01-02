"""F360: controles de pesquisa. Não gera previsões nem implementa modelos."""
from __future__ import annotations
import argparse,csv,json,hashlib,math,datetime as dt,collections
from pathlib import Path
from zoneinfo import ZoneInfo
BRT=ZoneInfo('America/Sao_Paulo')
MARKETS=('Gols','Finalizações','Chutes no gol','Escanteios'); PERIODS=('FT90','1T','2T')
SIDES=('Over','Under'); METHODS=('LV4_CONVENCIONAL','ELITE')
STATUS=('ACERTO','ERRO','ABSTER','N/D','VOID','ADIADO','PENDENTE ESTATÍSTICO','PENDENTE DOCUMENTAL','SIMULAÇÃO TARDIA')
COLS={'Gols':'gols','Finalizações':'finalizacoes','Chutes no gol':'chutes_no_alvo','Escanteios':'escanteios'}
PCOLS={'FT90':'jogo','1T':'1t','2T':'2t'}
DIMS={'LADO':['lado'],'METODO':['metodo'],'LIGA':['liga'],'MERCADO':['mercado'],'PERIODO':['periodo'],'LINHA':['mercado','periodo','lado','linha'],'FREQUENCIA':['frequencia_historica'],'LIGA_MERCADO':['liga','mercado'],'LIGA_MERCADO_PERIODO':['liga','mercado','periodo'],'LIGA_LADO':['liga','lado'],'METODO_LADO':['metodo','lado'],'MERCADO_PERIODO_LADO':['mercado','periodo','lado'],'FREQUENCIA_METODO':['frequencia_historica','metodo'],'DISPONIBILIDADE':['disponibilidade_linha'],'DEFASAGEM':['faixa_defasagem'],'ORIGEM':['origem_classe']}
def canonical(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def sha(x):return hashlib.sha256(x).hexdigest()
def timestamp(s):
 t=dt.datetime.fromisoformat(s.replace('Z','+00:00'))
 if t.tzinfo is None:raise ValueError('Horário sem fuso')
 return t

def readcsv(p):
 with open(p,encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def writecsv(p,rows,fields=None):
 rows=list(rows);fields=fields or list(dict.fromkeys(k for r in rows for k in r))
 with open(p,'x',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
def jsonout(p,x):
 with open(p,'x',encoding='utf-8') as f:json.dump(x,f,ensure_ascii=False,indent=2,allow_nan=False)
def loadjson(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def normalize_league(s):
 s=s.casefold()
 for k,v in [('brasileir','Brasileirão'),('bundesliga','Bundesliga'),('eliteserien','Eliteserien'),('eredivisie','Eredivisie'),('la liga','La Liga'),('liga europa','Liga Europa'),('liga portugal','Liga Portugal'),('ligue 1','Ligue 1'),('mls','MLS'),('premier league','Premier League'),('argentin','Argentina'),('saudi','Saudi Pro League'),('serie a italiana','Serie A italiana'),('super lig turquia','Süper Lig'),('superliga dinamarca','Superliga Dinamarca')]:
  if k in s:return v
 raise ValueError('Liga não mapeada: '+s)
def teamkey(s):
 s=s.strip().casefold();return {'red bull bragantino':'rb bragantino'}.get(s,s)
def composite(r):return (r['data'],normalize_league(r['competicao']),teamkey(r['mandante']),teamkey(r['visitante']))
def integer(x):
 if isinstance(x,bool) or x is None or str(x).strip()=='':raise ValueError('Contagem ausente/inválida')
 n=float(x)
 if not math.isfinite(n) or n<0 or not n.is_integer():raise ValueError('Contagem negativa/não inteira')
 return int(n)
def validate_statistics(stats):
 # Exactly 24 team counts; totals are computed, never replace unavailable values by zero.
 required={(m,p,t) for m in MARKETS for p in PERIODS for t in ('mandante','visitante')}
 got={(r['mercado'],r['periodo'],r['equipe']) for r in stats}
 if got!=required or len(stats)!=24:raise ValueError('Exigidos 24 valores únicos')
 values={}
 for r in stats:
  k=(r['mercado'],r['periodo'],r['equipe']);values[k]=integer(r['valor'])
  if r.get('tempo_regulamentar') is not True:raise ValueError('FT90/periodos sem comprovacao de tempo regulamentar')
  if r.get('origem') not in ('DIRETO','DERIVADO'):raise ValueError('Origem do valor não identificada')
  if not r.get('fonte_url') or not r.get('consulta_em'):raise ValueError('Fonte/consulta ausentes')
  timestamp(r['consulta_em'])
  if r['origem']=='DERIVADO' and (not r.get('formula') or not r.get('operandos_e_fontes')):raise ValueError('Derivação não documentada')
 for m in MARKETS:
  for t in ('mandante','visitante'):
   if values[m,'FT90',t]!=values[m,'1T',t]+values[m,'2T',t]:raise ValueError('FT90 != 1T+2T')
 for p in PERIODS:
  for t in ('mandante','visitante'):
   if values['Chutes no gol',p,t]>values['Finalizações',p,t]:raise ValueError('Alvo > finalizações')
 return values

def validate_base(path,expected_sha=None):
 raw=Path(path).read_bytes();rows=readcsv(path)
 if not rows or len(rows[0])!=55:raise ValueError('Base não tem 55 colunas')
 if expected_sha and sha(raw)!=expected_sha:raise ValueError('SHA da base divergente')
 ids=set();keys=set();today=dt.datetime.now(BRT).date().isoformat()
 for r in rows:
  if not r['id_fonte'] or r['id_fonte'] in ids or composite(r) in keys:raise ValueError('Duplicação ID/chave composta')
  ids.add(r['id_fonte']);keys.add(composite(r));dt.date.fromisoformat(r['data'])
  if r['data']>today:raise ValueError('Partida futura na base realizada')
  for m in COLS.values():
   for p in PCOLS.values():
    h,a,total=[integer(r[f'{m}_{t}_{p}']) for t in ('mandante','visitante','total')]
    if h+a!=total:raise ValueError('Soma das equipes divergente')
   for t in ('mandante','visitante'):
    if integer(r[f'{m}_{t}_jogo'])!=integer(r[f'{m}_{t}_1t'])+integer(r[f'{m}_{t}_2t']):raise ValueError('Soma dos períodos divergente')
  for p in PCOLS.values():
   for t in ('mandante','visitante'):
    if integer(r[f'chutes_no_alvo_{t}_{p}'])>integer(r[f'finalizacoes_{t}_{p}']):raise ValueError('Alvo > finalizações na base')
 return {'rows':len(rows),'columns':55,'sha256':sha(raw),'last_date':max(r['data'] for r in rows),'leagues':sorted({normalize_league(r['competicao']) for r in rows})}

def validate_snapshot(payload,receipt,protocol,base_path=None):
 # The receipt must come from observed connector readbacks, not manually backdated claims.
 if sha(canonical(payload))!=receipt['sha256_payload_canonico']:raise ValueError('Hash do payload divergente')
 if not receipt.get('git_readback_verified') or not receipt.get('drive_readback_verified'):raise ValueError('Publicação não comprovada')
 for k in ('git_commit','git_blob_sha','git_url','drive_id','drive_url','raw_source_sha256','raw_source_url'):
  if not receipt.get(k):raise ValueError('Evidência ausente: '+k)
 kickoff=timestamp(payload['inicio_previsto']);actual=timestamp(payload['inicio_efetivo']) if payload.get('inicio_efetivo') else None;deadline=min(kickoff,actual) if actual else kickoff;published=max(timestamp(receipt['git_published_at']),timestamp(receipt['drive_created_at']));created=timestamp(payload['criado_em'])
 # Conservative initial deadline; postponed matches do not silently extend revision deadlines.
 if not timestamp(protocol['publicacao_protocolo_em'])<timestamp(protocol['coorte_inicio']+'T00:00:00-03:00'):raise ValueError('Protocolo tardio: deslocar início antes da coorte')
 captured=timestamp(payload['fonte_capturada_em'])
 if payload.get('fonte_emitida_em') and timestamp(payload['fonte_emitida_em'])>captured:raise ValueError('Fonte emitida após captura')
 if not (captured<=created<=published<deadline):raise ValueError('Snapshot/publicação tardia ou cronologia inválida')
 for k in ('id_partida','liga','temporada','mandante','visitante','origem_previsao','versao_snapshot','base_partidas','base_sha256','base_ultima_data','commit_referencia'):
  if not payload.get(k):raise ValueError('Metadado ausente: '+k)
 if not protocol['coorte_inicio']<=kickoff.astimezone(BRT).date().isoformat()<=protocol['coorte_fim']:raise ValueError('Fora da coorte')
 if len(payload['celulas'])!=12:raise ValueError('Matriz precisa de 12 células')
 cells={(r['mercado'],r['periodo']) for r in payload['celulas']}
 if cells!={(m,p) for m in MARKETS for p in PERIODS}:raise ValueError('Célula duplicada/ausente')
 if payload['base_ultima_data']>created.astimezone(BRT).date().isoformat():raise ValueError('Base com dados posteriores ao snapshot')
 if payload.get('recencia_bloqueada') is not True or payload.get('aprovacao_operacional') is not False:raise ValueError('Bloqueio operacional deve permanecer')
 if base_path:
  info=validate_base(base_path,payload['base_sha256'])
  if info['rows']!=payload['base_partidas']:raise ValueError('Tamanho da base divergente')
  by={r['id_fonte']:r for r in readcsv(base_path)}
 else:by=None
 if len({c['id_sinal'] for c in payload['celulas']})!=12:raise ValueError('IDs de sinal duplicados')
 for c in payload['celulas']:
  for k in ('id_celula','lado','linha','metodo','frequencia_historica','media_historica','historicos_ids','janela_historica_original','origem_classe','versao_metodologica','commit_modelo','defasagem_dias','status_documental'):
   if k not in c:raise ValueError('Campo da celula ausente: '+k)
  fq=c['frequencia_historica']
  if fq is not None and (not math.isfinite(float(fq)) or not 0<=float(fq)<=1):raise ValueError('Frequencia deve ser proporcao ou null')
  if c['status_selecao'] not in ('SINAL','ABSTER','PENDENTE DOCUMENTAL'):raise ValueError('Status de seleção inválido')
  if c['status_selecao']=='SINAL':
   if c['lado'] not in SIDES or c['metodo'] not in METHODS:raise ValueError('Lado/método inválido')
   line=float(c['linha'])
   if not math.isfinite(line) or line<0:raise ValueError('Linha inválida')
   if c.get('origem_classe') not in ('MOTOR_REPRODUZIVEL_COMPROVADO','DOCUMENTAL_NAO_REPRODUZIVEL'):raise ValueError('Origem do sinal ausente')
   if c['origem_classe']=='MOTOR_REPRODUZIVEL_COMPROVADO' and (not c.get('commit_modelo') or not c.get('prova_reproducao_url')):raise ValueError('Reprodutibilidade não comprovada')
  for id_ in c.get('historicos_ids') or []:
   if by is not None and (id_ not in by or by[id_]['data']>=kickoff.astimezone(BRT).date().isoformat()):raise ValueError('Histórico ausente ou não anterior ao dia')
 return {'status':'VALIDADO_DOCUMENTAL_EXPERIMENTAL' if actual else 'CONGELADO_AGUARDA_CONFIRMACAO_INICIO_EFETIVO','prospectivo_verificado':actual is not None,'coorte_primaria':bool(actual and protocol['coorte_inicio']<=actual.astimezone(BRT).date().isoformat()<=protocol['coorte_fim']),'sha256':receipt['sha256_payload_canonico'],'publication_at':published.isoformat(),'operational_approved':False}

def grade(side,line,value):
 if value is None:return 'PENDENTE ESTATÍSTICO'
 if side not in SIDES:raise ValueError('Lado inválido')
 value=integer(value);line=float(line)
 if value==line:return 'VOID'
 return 'ACERTO' if (value>line if side=='Over' else value<line) else 'ERRO'
def wilson(a,n):
 if not n:return (None,None)
 z=1.95996398454005;p=a/n;den=1+z*z/n;mid=(p+z*z/(2*n))/den;half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den;return mid-half,mid+half
def sample(n):return 'PEQUENA' if n<30 else 'LIMITADA' if n<100 else 'INTERMEDIARIA' if n<300 else 'AMPLA'
def cluster_ci(rows,B=2000,seed=20261223):
 import numpy as np
 rows=[r for r in rows if r['resultado'] in ('ACERTO','ERRO')];ids=sorted({r['id_partida'] for r in rows})
 if len(ids)<10:return None,None
 by={k:[0,0] for k in ids}
 for r in rows:by[r['id_partida']][0]+=r['resultado']=='ACERTO';by[r['id_partida']][1]+=1
 arr=np.array([by[k] for k in ids]);rng=np.random.default_rng(seed);rates=[]
 for _ in range(B):
  a,n=arr[rng.integers(0,len(arr),len(arr))].sum(axis=0);rates.append(a/n)
 return tuple(float(x) for x in np.quantile(rates,[.025,.975]))
def stats(rows,B=0,seed=20261223):
 counts=collections.Counter(r['resultado'] for r in rows);a,e=counts['ACERTO'],counts['ERRO'];n=a+e;ev=[r for r in rows if r['resultado'] in ('ACERTO','ERRO')];games=len({r['id_partida'] for r in ev});lo,hi=wilson(a,n);cl,ch=cluster_ci(ev,B,seed) if B and games>=10 else (None,None)
 return {'partidas':games,'partidas_registradas':len({r['id_partida'] for r in rows}),'sinais_registrados':len(rows),'sinais_avaliados':n,'acertos':a,'erros':e,'taxa_acerto':a/n if n else None,'taxa_erro':e/n if n else None,'ic95_wilson_inf':lo,'ic95_wilson_sup':hi,'ic95_partida_inf':cl,'ic95_partida_sup':ch,'amostra':sample(games),'IC_partida_status':('DEGENERADO_SEM_VARIACAO;NAO_GARANTE_CERTEZA' if cl==ch else 'ESTIMADO_EXPLORATORIO') if cl is not None else 'N/D_MENOS_10_PARTIDAS_OU_NAO_SOLICITADO',**{s:counts[s] for s in STATUS if s not in ('ACERTO','ERRO')}}
def ensure_canonical(rows):
 seen=set()
 for r in rows:
  key=(r['id_partida'],r['mercado'],r['periodo'])
  if key in seen:raise ValueError('Dupla contagem de célula/revisão/método')
  seen.add(key)
  if r['resultado'] not in STATUS:raise ValueError('Resultado inválido')
  if r['resultado'] in ('ACERTO','ERRO','VOID') and (r.get('lado') not in SIDES or r.get('metodo') not in METHODS):raise ValueError('Método/lado não comprovado: manter pendente documental')
 return rows

def coverage(agenda_ids,rows,agenda_verified):
 if not agenda_verified:return {'celulas_esperadas':None,'cobertura_selecao':None,'taxa_abstencao':None,'cobertura_apuracao':None,'status':'N/D_AGENDA_NAO_CONFIRMADA'}
 ensure_canonical(rows);expected=12*len(set(agenda_ids));signals=sum(r.get('status_selecao')=='SINAL' for r in rows);abst=sum(r['resultado']=='ABSTER' for r in rows);evaluated=sum(r['resultado'] in ('ACERTO','ERRO','VOID') for r in rows)
 return {'celulas_esperadas':expected,'sinais_emitidos':signals,'ABSTER':abst,'celulas_sem_registro':expected-len(rows),'cobertura_selecao':signals/expected if expected else None,'taxa_abstencao':abst/expected if expected else None,'cobertura_apuracao':evaluated/signals if signals else None,'status':'SEM_JOGOS_CONFIRMADO' if not expected else 'CALCULADO'}

def rank(rows,B=0,seed=20261223):
 # The caller supplies only the canonical effective revisions and verified prospective cohort.
 ensure_canonical(rows);out=[]
 for dim,keys in DIMS.items():
  groups=collections.defaultdict(list)
  for r in rows:groups[tuple(str(r.get(k) if r.get(k) not in (None,'') else 'N/D') for k in keys)].append(r)
  for g,rr in groups.items():out.append({'dimensao':dim,'grupo':' | '.join(g),**dict(zip(keys,g)),**stats(rr,B,seed)})
 return sorted(out,key=lambda r:-(r['ic95_wilson_inf'] if r['ic95_wilson_inf'] is not None else -1))
def bh(p):
 n=len(p);order=sorted(range(n),key=lambda i:p[i]);q=[1.]*n;v=1.
 for j in range(n-1,-1,-1):i=order[j];v=min(v,p[i]*n/(j+1));q[i]=v
 return q

def contrasts(rows,plan):
 """Five frozen contrasts; cluster resampling keeps all signals from a match together."""
 import numpy as np
 rows=[r for r in rows if r.get('prospectivo_verificado') in (True,'True','true') and r.get('revisao_efetiva') in (True,'True','true') and r.get('coorte_primaria') in (True,'True','true') and r['resultado'] in ('ACERTO','ERRO')]
 ensure_canonical(rows);outputs=[]
 for con in plan['contrastes']:
  subset=[]
  for r in rows:
   v=r.get(con['variavel']);v=str(v)
   if v in con['grupo0']:arm=0
   elif v in con['grupo1']:arm=1
   else:continue
   if con.get('estratos') and any(r.get(k) in (None,'','N/D','ND') for k in con['estratos']):continue
   subset.append((r,arm))
  keys=con.get('estratos',[]);groups=collections.defaultdict(list)
  for r,arm in subset:groups[tuple(str(r[k]) for k in keys)].append((r,arm))
  if keys:groups={k:rs for k,rs in groups.items() if all(len({r['id_partida'] for r,a in rs if a==g})>=5 for g in (0,1))}
  use=[x for rs in groups.values() for x in rs];ng=[len({r['id_partida'] for r,a in use if a==g}) for g in (0,1)]
  if not use or min(ng)<30:
   outputs.append({'contraste':con['id'],'status':'N/D_SUPORTE_INSUFICIENTE','partidas_grupo0':ng[0],'partidas_grupo1':ng[1],'p_BH_input':1.,'p':None,'diferenca':None,'ic95_inf':None,'ic95_sup':None});continue
  ids=sorted({r['id_partida'] for r,a in use});ix={k:i for i,k in enumerate(ids)};strata=list(groups);arr=np.zeros((len(ids),len(strata),2,2))
  for s,rs in enumerate(groups.values()):
   for r,a in rs:arr[ix[r['id_partida']],s,a,0]+=r['resultado']=='ACERTO';arr[ix[r['id_partida']],s,a,1]+=1
  def difference(t):
   if np.any(t[:,:,1]==0):return None
   rates=t[:,:,0]/t[:,:,1];return float(np.mean(rates[:,1]-rates[:,0]))
  observed=difference(arr.sum(axis=0));rng=np.random.default_rng(plan['semente_bootstrap']);boot=[]
  for _ in range(plan['bootstrap_final']):
   x=difference(arr[rng.integers(0,len(ids),len(ids))].sum(axis=0))
   if x is not None:boot.append(x)
  if len(boot)<9500:outputs.append({'contraste':con['id'],'status':'N/D_REPLICAS_VALIDAS_INSUFICIENTES','p_BH_input':1.,'p':None});continue
  boot=np.array(boot);lo,hi=np.quantile(boot,[.025,.975]);p=float((1+np.sum(np.abs(boot-observed)>=abs(observed)))/(len(boot)+1));outputs.append({'contraste':con['id'],'status':'ESTIMADO','diferenca':observed,'ic95_inf':float(lo),'ic95_sup':float(hi),'p':p,'p_BH_input':p,'replicas_validas':len(boot),'partidas_grupo0':ng[0],'partidas_grupo1':ng[1],'estratos':len(strata),'familia_BH':5})
 for r,q in zip(outputs,bh([r['p_BH_input'] for r in outputs])):r['q_BH']=q if r['status']=='ESTIMADO' else None
 return outputs

def append_base(base_path,incremental_path,out_path):
 before=validate_base(base_path);rows=readcsv(base_path);new=readcsv(incremental_path);fields=list(rows[0]);ids={r['id_fonte']:r for r in rows};keys={composite(r) for r in rows};add=[];rejected=[]
 if new and list(new[0])!=fields:raise ValueError('Ordem das 55 colunas divergente')
 for r in new:
  if r['id_fonte'] in ids:rejected.append({'id':r['id_fonte'],'motivo':'JA_EXISTE_IDENTICO' if r==ids[r['id_fonte']] else 'CONFLITO_ID'});continue
  if composite(r) in keys:rejected.append({'id':r['id_fonte'],'motivo':'DUPLICACAO_CHAVE_COMPOSTA'});continue
  add.append(r);ids[r['id_fonte']]=r;keys.add(composite(r))
 raw=Path(base_path).read_bytes();buf=__import__('io').StringIO();w=csv.DictWriter(buf,fields,lineterminator='\n');w.writerows(add);payload=raw+(b'' if not add or raw.endswith(b'\n') else b'\n')+buf.getvalue().encode()
 # Validate a temporary copy before exposing output; original bytes remain untouched.
 temp=Path(str(out_path)+'.validating');
 with temp.open('xb') as f:f.write(payload)
 try:after=validate_base(temp)
 except:temp.unlink();raise
 if Path(out_path).exists():temp.unlink();raise FileExistsError(out_path)
 temp.rename(out_path)
 assert Path(out_path).read_bytes().startswith(raw) and sha(Path(base_path).read_bytes())==before['sha256']
 return {'before':before,'after':after,'incorporadas':len(add),'rejeitadas':rejected}

def main():
 p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest='cmd',required=True)
 a=s.add_parser('validar-base');a.add_argument('base');a.add_argument('--sha256')
 a=s.add_parser('validar-snapshot');a.add_argument('payload');a.add_argument('receipt');a.add_argument('protocolo');a.add_argument('--base')
 a=s.add_parser('validar-estatisticas');a.add_argument('stats')
 a=s.add_parser('rankings');a.add_argument('audit');a.add_argument('out');a.add_argument('--bootstrap',type=int,default=2000)
 a=s.add_parser('robustez');a.add_argument('audit');a.add_argument('plan');a.add_argument('out')
 a=s.add_parser('integrar-base');a.add_argument('base');a.add_argument('incremental');a.add_argument('out');a.add_argument('receipt')
 a=p.parse_args()
 if a.cmd=='validar-base':r=validate_base(a.base,a.sha256)
 elif a.cmd=='validar-snapshot':r=validate_snapshot(loadjson(a.payload),loadjson(a.receipt),loadjson(a.protocolo),a.base)
 elif a.cmd=='validar-estatisticas':validate_statistics(loadjson(a.stats));r={'status':'VALIDO','valores':24}
 elif a.cmd=='rankings':
  rr=readcsv(a.audit);rr=[r for r in rr if all(r.get(k) in (True,'True','true') for k in ('prospectivo_verificado','revisao_efetiva','coorte_primaria'))];ranked=rank(rr,a.bootstrap);writecsv(a.out,ranked,['dimensao','grupo',*list(dict.fromkeys(k for d in DIMS.values() for k in d)),*stats([])]);r={'grupos':len(ranked),'sinais_avaliados':sum(r['resultado'] in ('ACERTO','ERRO') for r in rr)}
 elif a.cmd=='robustez':r=contrasts(readcsv(a.audit),loadjson(a.plan));jsonout(a.out,r)
 else:r=append_base(a.base,a.incremental,a.out);jsonout(a.receipt,r)
 print(json.dumps(r,ensure_ascii=False,indent=2,allow_nan=False))
if __name__=='__main__':main()
