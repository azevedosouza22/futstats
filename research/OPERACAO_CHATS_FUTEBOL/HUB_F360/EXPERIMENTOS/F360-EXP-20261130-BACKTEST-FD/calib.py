import json,collections
R=json.load(open('rows.json'))
M=[('Gols FT','tot','n10',[1.5,2.5,3.5]),('Gols 1T','ht','n10_ht',[0.5,1.5]),('Escanteios FT','cor','n10_cor',[8.5,9.5,10.5]),
   ('Finalizações FT','sh','n10_sh',[20.5,22.5,24.5,26.5]),('Chutes no gol FT','sot','n10_sot',[6.5,7.5,8.5])]
out=[]
print(f"{'Mercado':18s} {'Linha':>5s} | {'base':>6s} | " + " | ".join(f"{k:>2d}/10 (n) real" for k in (5,7,8,9,10)))
for nome,key,hk,lines in M:
    for L in lines:
        tot=[r for r in R if hk in r and r.get(key) is not None and None not in r[hk]]
        base=sum(1 for r in tot if r[key]>L)/len(tot)
        b=collections.defaultdict(lambda:[0,0])
        for r in tot:
            h=sum(1 for x in r[hk] if x>L); b[h][0]+=1; b[h][1]+= r[key]>L
        cells=[]
        for k in (5,7,8,9,10):
            n,w=b[k]; cells.append(f"{(w/n*100 if n else 0):5.1f}% ({n:4d})")
            out.append(dict(mercado=nome,linha=L,hits=k,n=n,real=round(w/n,4) if n else None,base=round(base,4)))
        print(f"{nome:18s} {L:5.1f} | {base*100:5.1f}% | "+" | ".join(cells))
json.dump(out,open('calibracao_lv4.json','w'),indent=1,ensure_ascii=False)
