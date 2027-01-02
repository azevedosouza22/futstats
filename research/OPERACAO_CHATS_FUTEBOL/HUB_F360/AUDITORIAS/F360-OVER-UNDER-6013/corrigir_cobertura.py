from pathlib import Path
import csv,json,collections
P=Path(__file__).parent
rows=list(csv.DictReader((P/'AUDITORIA_INDIVIDUAL_SINAIS.csv').open(encoding='utf-8-sig')));ranks=list(csv.DictReader((P/'RANKINGS_COMPLETOS.csv').open(encoding='utf-8-sig')))
co={}
for r in rows:
 co.setdefault('RETROSPECTIVO_TOTAL' if r['populacao']=='RETROSPECTIVO' else 'DOCUMENTAL_12_20_SEM18',[]).append(r)
 if r['populacao']=='RETROSPECTIVO':co.setdefault(r['bloco_temporal'],[]).append(r);co.setdefault('HISTORICO_ATE_11DEZ' if r['data']<'2026-12-12' else 'REPLAY_12_20_SEPARADO',[]).append(r)
 elif r['data']=='2026-12-20':co.setdefault('DOCUMENTAL_20DEZ',[]).append(r)
cache={}
for r in ranks:
 r['cobertura_interna_grupo']=r['cobertura'];den=int(r['oportunidades_comuns'])
 if 'METODO' in r['dimensao']:
  fields=[k for k in ['liga','mercado','periodo','frequencia'] if r.get(k) and k!='metodo'];key=(r['coorte'],tuple((k,r[k]) for k in fields))
  if key not in cache:cache[key]=sum(int(x['elegivel']) for x in co[r['coorte']] if all(x.get(k)==r[k] for k in fields))
  den=cache[key];r['oportunidades_comuns']=den
 r['cobertura']=int(r['sinais'])/den if den and r['status_lado']!='REGRA_UNDER_NAO_IMPLEMENTADA' else None
 r['denominador_cobertura']='Oportunidades elegiveis comuns;ABSTERsem lado nao distribuido'
fields=list(dict.fromkeys(k for r in ranks for k in r))
def w(fn,rs):
 with (P/fn).open('w',encoding='utf-8-sig',newline='') as f:x=csv.DictWriter(f,fields,extrasaction='ignore');x.writeheader();x.writerows(rs)
w('RANKINGS_COMPLETOS.csv',ranks)
for fn,dims in [('RANKING_OVER_UNDER_POR_LIGA.csv',['GERAL','LIGA']),('RANKING_POR_MERCADO_E_PERIODO.csv',['MERCADO','PERIODO','MERCADO_PERIODO','LIGA_MERCADO','LIGA_MERCADO_PERIODO']),('RANKING_POR_LINHA_E_FREQUENCIA.csv',['LINHA','LINHA_FREQUENCIA','FREQUENCIA','LIGA_FREQUENCIA']),('COMPARATIVO_LV4_ELITE.csv',['METODO','METODO_MERCADO_PERIODO','METODO_FREQUENCIA'])]:w(fn,[r for r in ranks if r['dimensao'] in dims])
key=lambda r:(r['coorte'],r['dimensao'],r['grupo'],r['lado']);look={key(r):r for r in ranks};d=json.loads((P/'workbook_data.json').read_text())
for tab in ['rankings','temporal','linhas']:
 for r in d[tab]:
  fixed=look[key(r)];r['cobertura']=fixed['cobertura'];r['cobertura_interna_grupo']=float(fixed['cobertura_interna_grupo']) if fixed['cobertura_interna_grupo'] not in [None,''] else None;r['oportunidades_comuns']=int(fixed['oportunidades_comuns'])
(P/'workbook_data.json').write_text(json.dumps(d,ensure_ascii=False,indent=2));print('Denominadores comuns aplicados sem recalcular acertos,linhas oubootstrap')
