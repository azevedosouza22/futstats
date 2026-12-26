"""Gera tabela de calibração v1.2-F: P(real | k/10 no histórico 5+5, mercado, período, linha, direção)."""
import csv,json,collections,sys
sys.path.insert(0,'bt'); import load
PRIOR=50
tab={}
def add(src,mkt,per,series):
    # series: list of (hist10 list, real)
    lines={'Gols':{'1T':[0.5,1.5],'2T':[0.5,1.5,2.5]},'Escanteios':{'FT':[7.5,8.5,9.5,10.5,11.5],'1T':[2.5,3.5,4.5,5.5],'2T':[3.5,4.5,5.5,6.5]}}[mkt][per]
    for L in lines:
        for d in ('Acima','Abaixo'):
            ok=lambda v:(v>L) if d=='Acima' else (v<L)
            base=sum(ok(r) for h,r in series)/len(series)
            b=collections.defaultdict(lambda:[0,0])
            for h,r in series:
                k=sum(ok(v) for v in h); b[k][0]+=1; b[k][1]+=ok(r)
            for k in range(11):
                n,w=b[k]; p=(w+PRIOR*base)/(n+PRIOR)
                tab[f"{mkt}|{per}|{L}|{d}|{k}"]=dict(p=round(p,4),n=n,base=round(base,4),fonte=src)
# football-data: gols 1T, escanteios FT
R=json.load(open('bt/rows.json'))
s=[(r['n10_ht'],r['ht']) for r in R if 'n10_ht' in r and r['ht'] is not None and None not in r['n10_ht']]; add('football-data 8 ligas','Gols','1T',s)
s=[(r['n10_cor'],r['cor']) for r in R if 'n10_cor' in r and r['cor'] is not None and None not in r['n10_cor']]; add('football-data 8 ligas','Escanteios','FT',s)
# CP18: escanteios 1T/2T, gols 2T
C=list(csv.DictReader(open('cp18/BASE_EXPERIMENTAL_CP18_5879_55COL.csv',encoding='utf-8-sig')))
seen=set();G=[]
for r in C:
    if r['id_fonte'] in seen: continue
    seen.add(r['id_fonte'])
    try: v=tuple(float(r[k]) for k in ('escanteios_total_1t','escanteios_total_2t','gols_total_2t'))
    except: continue
    G.append((r['data'],r['competicao'],r['mandante'],r['visitante'])+v)
G.sort(); H=collections.defaultdict(list); S={0:[],1:[],2:[]}
for d,lg,h,a,*v in G:
    hh=H[(lg,h)][-5:]; ha=H[(lg,a)][-5:]
    if len(hh)==5 and len(ha)==5:
        for i in range(3): S[i].append(([x[i] for x in hh+ha],v[i]))
    H[(lg,h)].append(v); H[(lg,a)].append(v)
add('CP18 Flashscore','Escanteios','1T',S[0]); add('CP18 Flashscore','Escanteios','2T',S[1]); add('CP18 Flashscore','Gols','2T',S[2])
json.dump(tab,open('CALIBRACAO_V12F.json','w'),indent=0,ensure_ascii=False)
print(len(tab),'células;',{k:len(v) for k,v in S.items()})
