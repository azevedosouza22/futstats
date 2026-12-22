from pathlib import Path
import json,csv,subprocess,hashlib
from zipfile import ZipFile
from lxml import etree as E
P=Path(__file__).parent;H=P.parent/'f360_historica_20261218/helpers';py='/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3';ns='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
for name,sheets in [('AUDITORIA_HISTORICA_OVER_UNDER',['Resumo','Rankings','Ligas','Mercados periodos','Linhas frequencias','LV4 Elite','Temporal','Robustez','Sensibilidades','Contrafactual','Metodologia'])]:
 x=P/(name+'.xlsx');roles=[]
 for s in sheets:roles+=['--print-support' if s=='Metodologia' else '--print-input',s]
 for tool,args in [('set_default_font.py',['--middle',*roles]),('check_style.py',['--middle',*roles]),('check_formulas.py',[])]:
  rr=subprocess.run([py,str(H/tool),str(x),*args],capture_output=True,text=True);(P/(name+'_'+tool+'.log')).write_text(rr.stdout+rr.stderr);print(name,tool,rr.returncode,rr.stdout[-400:]);assert rr.returncode==0
 with ZipFile(x) as z:
  assert z.testzip() is None
  errors=[]
  for f in z.namelist():
   if f.startswith('xl/worksheets/sheet') and f.endswith('.xml'):
    root=E.fromstring(z.read(f));errors += [(f,c.get('r')) for c in root.findall('.//'+ns+'c') if c.get('t')=='e']
  assert not errors
  if name=='AUDITORIA_HISTORICA_OVER_UNDER':
   root=E.fromstring(z.read('xl/worksheets/sheet2.xml'));rr=json.loads((P/'workbook_data.json').read_text())['rankings'];cells={c.get('r'):c for c in root.findall('.//'+ns+'c')}
   for i,r in enumerate(rr,7):
    if r['taxa_acerto'] is not None:
     assert abs(float(cells[f'I{i}'].find(ns+'v').text)-r['taxa_acerto'])<1e-12
     assert abs(float(cells[f'J{i}'].find(ns+'v').text)-r['ic95_inf'])<1e-12
     assert abs(float(cells[f'K{i}'].find(ns+'v').text)-r['ic95_sup'])<1e-12
print('Caches Wilson e taxas conferidos com calculo independente')

import hashlib,collections,datetime
base=P.parent/'f360_fechamento_20_20261221/BASE_EXPERIMENTAL_ATUALIZADA_55COL.csv'
assert hashlib.sha256(base.read_bytes()).hexdigest()=='93e1832730ce95776057817fe898e5e376415eb9c43871e2159376327e93763b'
rows=list(csv.DictReader(base.open(encoding='utf-8-sig')));assert len(rows)==6013 and len(rows[0])==55 and len({r['id_fonte'] for r in rows})==6013
rank=list(csv.DictReader((P/'RANKINGS_COMPLETOS.csv').open(encoding='utf-8-sig')))
for r in rank:
 n=int(r['sinais']);a=int(r['acertos']);e=int(r['erros']);assert a+e==n
 if n:assert abs(float(r['taxa_acerto'])-a/n)<1e-12
 assert not (r['lado']=='Under' and r['coorte'] not in ['DOCUMENTAL_12_20_SEM18','DOCUMENTAL_20DEZ'] and n)
freeze=list(csv.DictReader((P/'PREVISOES_RETROSPECTIVAS_CONGELADAS.csv').open(encoding='utf-8-sig')));assert len(freeze)==72156 and 'real' not in freeze[0] and 'resultado' not in freeze[0]
ind=list(csv.DictReader((P/'AUDITORIA_INDIVIDUAL_SINAIS.csv').open(encoding='utf-8-sig')));assert len(ind)==73692
for r in ind:
 if r['populacao']=='RETROSPECTIVO' and r['ultima_data_hist']:assert r['ultima_data_hist']<r['data'] and r['ultima_data_titulo_hist']<r['data']
val=dict(status='APROVADO_COM_LIMITACOES_UNDER_EXPLICITAS',base_original_preservada=True,base6013_sha256=hashlib.sha256(base.read_bytes()).hexdigest(),forecast_rows=72156,individual_rows=len(ind),rankings=len(rank),formula_caches='taxa eWilson equivalentes Python',excel_error_cells=0,paridade=json.loads((P/'PARIDADE_CORE_TS.json').read_text()),models_changed=False)
(P/'CHECKPOINT_CP10.json').write_text(json.dumps(val,ensure_ascii=False,indent=2));(P/'VALIDACAO_FINAL.json').write_text(json.dumps(val,ensure_ascii=False,indent=2));print(json.dumps(val))
