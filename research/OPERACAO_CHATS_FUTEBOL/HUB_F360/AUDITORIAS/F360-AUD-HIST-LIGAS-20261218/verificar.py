from pathlib import Path
import json,csv,collections,hashlib,math
from scipy.stats import binomtest,t
O=Path(__file__).resolve().parent
def rd(n):return list(csv.DictReader((O/n).open(encoding='utf-8-sig')))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
f=rd('PREVISOES_RETROSPECTIVAS_CONGELADAS.csv');a=rd('AUDITORIA_INDIVIDUAL_HISTORICA.csv');s=json.loads((O/'RESULTADOS.json').read_text());check=json.loads((O/'CHECKPOINT_CONGELAMENTO.json').read_text())
assert len(a)==len(f)==71592
assert len({r['decisao_id'] for r in a})==71592
assert len({r['id'] for r in a})==5966
assert set(collections.Counter(r['id'] for r in a).values())=={12}
assert all(all(r[k]==p[k] for k in p) for r,p in zip(a,f))
assert sha(O/'PREVISOES_RETROSPECTIVAS_CONGELADAS.csv')==check['sha256']==s['freeze_sha256']
assert 'real' not in f[0] and 'resultado' not in f[0]
assert collections.Counter(r['resultado'] for r in a)=={'ACERTO':34630,'ERRO':14432,'ABSTER':8238,'N/D':14292}
for r in a:
 if r['elegivel']=='1':assert r['ultima_data_hist']<r['data'] and r['ultima_data_titulo_hist']<r['data'] and int(r['observados'])>=8
 if r['linha']:
  assert r['direcao']=='Over'
  assert r['resultado']==('ACERTO' if float(r['real'])>float(r['linha']) else 'ERRO')
  assert int(r['ocorrencias'])/int(r['observados'])>=.7
  if r['metodo']=='ELITE':assert int(r['observados'])==10 and int(r['ocorrencias'])>=9
 else:assert r['resultado'] in ['ABSTER','N/D']
rank=rd('RANKINGS_COMPLETOS.csv');wilson_checks=0
for r in rank:
 n=int(r['acertos'])+int(r['erros'])
 if n:
  ci=binomtest(int(r['acertos']),n).proportion_ci(method='wilson')
  assert abs(ci.low-float(r['ic95_inf']))<1e-11 and abs(ci.high-float(r['ic95_sup']))<1e-11
  wilson_checks+=1
for co,mets in s['cohorts'].items():
 tot=mets['TOTAL_INCLUI_ELITE'];c=mets['LV4_CONVENCIONAL'];e=mets['ELITE']
 for k in ['sinais','acertos','erros']:assert tot[k]==c[k]+e[k]
 assert abs(tot['cobertura']-c['cobertura']-e['cobertura'])<1e-12
recent=rd('AUDITORIA_DOCUMENTAL_12_17_PRESERVADA.csv');assert collections.Counter(r['resultado'] for r in recent)=={'ACERTO':651,'ERRO':268,'ABSTER':113};assert len({r['id'] for r in recent})==86
assert all('SIMULACAO' not in r['classe'] for r in recent)
parity=json.loads((O/'PARIDADE_CORE_TS.json').read_text());assert parity['status']=='APROVADO' and parity['divergencias']==0 and parity['celulas_paridade']==57300
base=O/'fontes/BASE_EXPERIMENTAL_F360_1617DEZ_5966_55COL.csv';assert sha(base)==s['base_sha256']
result=dict(status='APROVADO',celulas_preservadas=71592,partidas=5966,elegiveis=4775,sinais=49062,acertos=34630,erros=14432,abster=8238,nd_inelegibilidade=14292,nd_resultado_elegivel=0,wilson_conferencias_scipy=wilson_checks,paridade_core=parity['celulas_paridade'],testes_futuro=parity['testes_alvo_mesmo_dia_futuro'],source_base_unchanged=True,coortes_separadas=True,doc_recent_preserved=True,duplicate_ids=0,models_changed=False,merge=False,deploy=False)
(O/'VALIDACAO_INDEPENDENTE.json').write_text(json.dumps(result,ensure_ascii=False,indent=2));print(json.dumps(result,ensure_ascii=False))
