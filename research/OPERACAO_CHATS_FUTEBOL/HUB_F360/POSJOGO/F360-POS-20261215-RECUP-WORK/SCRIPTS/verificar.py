import pathlib,json,csv,hashlib
p=pathlib.Path(__file__).parent;o=p/'out';s=p/'source'
def rd(f):return list(csv.DictReader(open(f,encoding='utf-8-sig')))
a=rd(o/'AUDITORIA_INDIVIDUAL.csv');f=rd(s/'DECISOES_408_CONGELADAS.csv');inc=rd(o/'BASE_INCREMENTAL_55COL.csv');b=rd(o/'BASE_EXPERIMENTAL_F360_15DEZ_5961_55COL.csv');old=rd(s/'BASE_ORIGEM_5959_55COL.csv')
assert len(a)==24 and len(b)==5961 and b[:5959]==old and len(inc)==2
assert len({x['id_fonte'] for x in b})==5961
for x,y in zip(a,f):
 assert all(x[k]==y[k] for k in y)
 if x['linha']=='N/D':assert x['resultado']=='ABSTER';continue
 v=int(x['total_real']);l=float(x['linha']);assert x['resultado']==('ACERTO' if v>l else 'VOID' if v==l else 'ERRO')
for r in inc:
 assert len(r)==55
 for m in ['gols','finalizacoes','chutes_no_alvo','escanteios']:
  for side in ['mandante','visitante']:assert int(r[f'{m}_{side}_jogo'])==int(r[f'{m}_{side}_1t'])+int(r[f'{m}_{side}_2t'])
  for per in ['jogo','1t','2t']:assert int(r[f'{m}_total_{per}'])==int(r[f'{m}_mandante_{per}'])+int(r[f'{m}_visitante_{per}'])
 for side in ['mandante','visitante']:
  for per in ['jogo','1t','2t']:assert int(r[f'chutes_no_alvo_{side}_{per}'])<=int(r[f'finalizacoes_{side}_{per}'])
m=json.load(open(o/'MANIFESTO_VALIDACAO.json'))
for name,h in m['sha256'].items():assert hashlib.sha256((o/name).read_bytes()).hexdigest()==h,name
print('APROVADO:24congeladas,48valores,5961IDs,5959preservados;manifesto conferido.')
