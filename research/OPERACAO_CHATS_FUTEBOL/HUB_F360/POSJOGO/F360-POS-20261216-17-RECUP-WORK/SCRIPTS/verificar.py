import pathlib,csv,json,hashlib,collections
P=pathlib.Path(__file__).parent;O=P/'out';S=P/'source'
def rd(p):return list(csv.DictReader(open(p,encoding='utf-8-sig')))
a=rd(O/'AUDITORIA_INDIVIDUAL_16_17.csv');f=rd(S/'DECISOES_408_CONGELADAS.csv');b=rd(O/'BASE_EXPERIMENTAL_F360_1617DEZ_5966_55COL.csv');old=rd(S/'BASE_ORIGEM_5961_55COL.csv');inc=rd(O/'INCREMENTAL_16_17_DEZ_55COL.csv');allrows=rd(O/'AUDITORIA_CONSOLIDADA_12_17.csv')
assert len(b)==5966 and b[:5961]==old and len(set(x['id_fonte'] for x in b))==5966 and len(inc)==5
assert not ({x['id_fonte'] for x in inc}&{x['id_fonte'] for x in old})
counts=collections.Counter()
for r in b:
 assert len(r)==55
 for m in ['gols','finalizacoes','chutes_no_alvo','escanteios']:
  for side in ['mandante','visitante']:
   v=[int(r[f'{m}_{side}_{p}']) for p in ['jogo','1t','2t']];assert min(v)>=0 and v[0]==v[1]+v[2];counts['periodo']+=1
  for p in ['jogo','1t','2t']:assert int(r[f'{m}_total_{p}'])==int(r[f'{m}_mandante_{p}'])+int(r[f'{m}_visitante_{p}']);counts['total']+=1
 for side in ['mandante','visitante']:
  for p in ['jogo','1t','2t']:assert int(r[f'chutes_no_alvo_{side}_{p}'])<=int(r[f'finalizacoes_{side}_{p}']);counts['SOT']+=1
for x,y in zip(a,f):
 assert all(x[k]==y[k] for k in y)
 if x['linha']=='N/D':assert x['resultado']=='ABSTER';continue
 v=int(x['total_real']);l=float(x['linha']);assert x['resultado']==('ACERTO' if v>l else 'VOID' if v==l else 'ERRO')
assert len(a)==60 and len(allrows)==1032
assert all(x.get('classe_original')!='SIMULACAO_TARDIA' for x in allrows)
assert not ({x['decisao_id'] for x in allrows}&{x['decisao_id'] for x in a if x['classe_original']=='SIMULACAO_TARDIA'})
assert collections.Counter(x['resultado'] for x in allrows)=={'ACERTO':651,'ERRO':268,'ABSTER':113}
m=json.load(open(O/'MANIFEST_SHA256.json'))
for n,h in m['sha256'].items():assert hashlib.sha256((O/n).read_bytes()).hexdigest()==h,n
print(json.dumps({'status':'APROVADO','whole_base_checks':dict(counts),'preserved':5961,'base':5966,'regular_aggregate':dict(collections.Counter(x['resultado'] for x in allrows)),'late_excluded':12}))
