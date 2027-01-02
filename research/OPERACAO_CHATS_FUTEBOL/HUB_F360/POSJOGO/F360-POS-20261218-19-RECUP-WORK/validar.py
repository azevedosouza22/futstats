from pathlib import Path
import json,csv,subprocess,hashlib
from zipfile import ZipFile
from lxml import etree as E
P=Path(__file__).parent;H=P.parent/'f360_historica_20261218/helpers';py='/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3';ns='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
for name,sheets in [('RANKING_COMPLETO_IC95',['Rankings','Sinais','Adiamentos','Pendencias','Metodologia']),('AUDITORIA_LIGA_TURCA',['Turquia linhas','Janelas','Metodologia'])]:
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
  if name=='RANKING_COMPLETO_IC95':
   root=E.fromstring(z.read('xl/worksheets/sheet1.xml'));rr=json.loads((P/'workbook_data.json').read_text())['rankings'];cells={c.get('r'):c for c in root.findall('.//'+ns+'c')}
   for i,r in enumerate(rr,7):
    if r['taxa_acerto'] is not None:
     assert abs(float(cells[f'I{i}'].find(ns+'v').text)-r['taxa_acerto'])<1e-12
     assert abs(float(cells[f'J{i}'].find(ns+'v').text)-r['ic95_inf'])<1e-12
     assert abs(float(cells[f'K{i}'].find(ns+'v').text)-r['ic95_sup'])<1e-12
print('Caches Wilson e taxas conferidos com calculo independente')
# Full CSV validation, not only incremental.
rows=list(csv.DictReader((P/'BASE_EXPERIMENTAL_ATUALIZADA_55COL.csv').open(encoding='utf-8-sig')));assert len(rows)==5996 and len(rows[0])==55 and len({r['id_fonte'] for r in rows})==5996
v={'status':'APROVADO_ESTRUTURA_E_ARITMETICA','partidas':5996,'incremental':30,'valores_diretos':720,'formulas_xlsx':'caches equivalentes Wilson Python','pendencias_documentais':True,'revisao_visual_pdf':True,'modelo_alterado':False}
(P/'VALIDACAO.json').write_text(json.dumps(v,indent=2))
