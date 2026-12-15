import pathlib,csv,json,hashlib,collections
p=pathlib.Path(__file__).parent;o=p/'out';s=p/'source'
def rd(f):return list(csv.DictReader(open(f,encoding='utf-8-sig')))
a=rd(o/'AUDITORIA_INDIVIDUAL.csv');b=rd(o/'BASE_EXPERIMENTAL_F360_1314DEZ_5959_55COL.csv');old=rd(s/'BASE_ORIGEM_5913_55COL.csv');inc=rd(o/'BASE_INCREMENTAL_55COL.csv');frozen=rd(s/'DECISOES_408_CONGELADAS.csv')
assert b[:5913]==old and len(b)==5959 and len(inc)==46 and len(a)==552
assert len(set(x['id_fonte'] for x in b))==len(b)
assert not ({x['id_fonte'] for x in old}&{x['id_fonte'] for x in inc})
checks=collections.Counter()
for r in inc:
 assert len(r)==55 and r['data'] in ['2026-12-13','2026-12-14']
 for m in ['gols','finalizacoes','chutes_no_alvo','escanteios']:
  for side in ['mandante','visitante']:
   assert int(r[f'{m}_{side}_jogo'])==int(r[f'{m}_{side}_1t'])+int(r[f'{m}_{side}_2t']);checks['periodo']+=1
  for per in ['jogo','1t','2t']:
   assert int(r[f'{m}_total_{per}'])==int(r[f'{m}_mandante_{per}'])+int(r[f'{m}_visitante_{per}']);checks['total']+=1
 for per in ['jogo','1t','2t']:
  for side in ['mandante','visitante']:
   assert int(r[f'chutes_no_alvo_{side}_{per}'])<=int(r[f'finalizacoes_{side}_{per}']);checks['SOT']+=1
for x,y in zip(a,frozen):
 assert all(x[k]==y[k] for k in y)
 if x['linha']=='N/D':assert x['resultado']=='ABSTER'
 else:
  v=int(x['total_real']);line=float(x['linha']);win=v>line if x['direcao']=='Over' else v<line
  expected='ACERTO' if win else 'VOID' if v==line else 'ERRO';assert x['resultado']==expected
m=json.load(open(o/'MANIFESTO_VALIDACAO.json'))
for name,h in m['sha256'].items():assert hashlib.sha256((o/name).read_bytes()).hexdigest()==h,name
print(json.dumps({'checks':dict(checks),'frozen_preserved':552,'counts':dict(collections.Counter(x['resultado'] for x in a)),'base':len(b),'hashes_verified':len(m['sha256'])}))
