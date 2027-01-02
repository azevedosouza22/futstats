import json,random,collections,math
R=json.load(open('rows.json'))
def devig(a,b): return (1/a)/((1/a)+(1/b))
random.seed(1)
def fair_close(r,d):
    a,b=(r['poc'],r['puc']) if r.get('poc') and r.get('puc') else (r.get('aoc'),r.get('auc'))
    if not a or not b: return None
    p=devig(a,b); return p if d=='O' else 1-p
def summarize(name,bets):
    if not bets: print(f"{name:42s} n=0"); return None
    n=len(bets); pnl=[b[0] for b in bets]; hit=sum(1 for b in bets if b[0]>0)/n
    roi=sum(pnl)/n
    bs=[]
    for _ in range(400):
        s=[random.choice(pnl) for _ in range(n)]; bs.append(sum(s)/n)
    bs.sort(); lo,hi=bs[10],bs[389]
    clv=[b[1] for b in bets if b[1] is not None]; c=sum(clv)/len(clv) if clv else float('nan')
    odd=sum(b[2] for b in bets)/n
    print(f"{name:42s} n={n:5d} acerto={hit*100:5.1f}% odd_media={odd:4.2f} ROI={roi*100:+6.1f}% IC95=[{lo*100:+.1f},{hi*100:+.1f}] CLV={c*100:+.1f}%")
    return dict(nome=name,n=n,acerto=round(hit,4),odd_media=round(odd,3),roi=round(roi,4),ic95=[round(lo,4),round(hi,4)],clv=round(c,4))
def bet(r,d,odd):
    win=(r['tot']>2.5) if d=='O' else (r['tot']<2.5)
    fc=fair_close(r,d)
    clv=(odd*fc-1) if fc else None
    return ((odd-1) if win else -1.0, clv, odd)
def strat(fn,use='b365',filt=lambda r:True):
    out=[]
    for r in R:
        if not (r.get('o') and r.get('u')) or not filt(r): continue
        o,u=(r['o'],r['u']) if use=='b365' else (r.get('mo') or r['o'], r.get('mu') or r['u'])
        for d,odd in (('O',o),('U',u)):
            if fn(r,d,odd,r['o'],r['u']): out.append(bet(r,d,odd))
    return out
def ind(r,d,o,u):
    if 'n10' not in r: return None
    pm=devig(o,u); pm=pm if d=='O' else 1-pm
    hits=sum(1 for x in r['n10'] if (x>2.5 if d=='O' else x<2.5))
    return pm,(hits+20*pm)/30,hits
def s_v1(r,d,odd,o,u):
    x=ind(r,d,o,u); 
    if not x: return False
    pm,p,h=x; return p*odd-1>=0.08 and p-pm>=0.08 and odd<=2.2
def s_v11(r,d,odd,o,u):
    x=ind(r,d,o,u)
    if not x: return False
    pm,p,h=x; pc=p-0.03; return 1.40<=odd<=2.00 and pc>=0.58 and pc*odd-1>=0.05
def s_lv4(th):
    def f(r,d,odd,o,u):
        if 'n10' not in r: return False
        return sum(1 for x in r['n10'] if (x>2.5 if d=='O' else x<2.5))>=th
    return f
def s_elite(r,d,odd,o,u):
    if 'n10' not in r or d!='O': return False
    return sum(1 for x in r['n10'] if x>2.5)>=9 and sum(r['n10'])/10-2.5>=0.8
def s_pois(ev,blend=1.0,lo=1.4,hi=2.2):
    def f(r,d,odd,o,u):
        if 'p_pois_over' not in r: return False
        pm=devig(o,u); p=blend*r['p_pois_over']+(1-blend)*pm
        p=p if d=='O' else 1-p
        return lo<=odd<=hi and p*odd-1>=ev
    return f
res=[]
print("=== Gols FT 2.5 — 8 ligas, 2019/20 a 2026/27 (odds Bet365 de abertura; CLV vs Pinnacle fechamento) ===")
res.append(summarize("Sempre Over",strat(lambda r,d,odd,o,u:d=='O')))
res.append(summarize("Sempre Under",strat(lambda r,d,odd,o,u:d=='U')))
res.append(summarize("LV4 >=7/10 (direção do histórico)",strat(s_lv4(7))))
res.append(summarize("LV4 >=8/10",strat(s_lv4(8))))
res.append(summarize("LV4 >=9/10",strat(s_lv4(9))))
res.append(summarize("LV4 Elite Over (9/10 + margem 0,8)",strat(s_elite)))
res.append(summarize("IND-F360-v1 SELECIONAR",strat(s_v1)))
res.append(summarize("v1.1-F",strat(s_v11)))
res.append(summarize("Poisson EV>=5%",strat(s_pois(0.05))))
res.append(summarize("Poisson EV>=10%",strat(s_pois(0.10))))
res.append(summarize("Poisson 50% + mercado 50%, EV>=3%",strat(s_pois(0.03,0.5))))
res.append(summarize("Poisson 50/50 EV>=3% com MELHOR odd",strat(s_pois(0.03,0.5),use='max')))
res.append(summarize("v1.1-F com MELHOR odd",strat(s_v11,use='max')))
print("\n=== Por temporada: v1.1-F e Poisson 50/50 ===")
by={}
for ss in sorted({r['ss'] for r in R}):
    summarize(f"v1.1-F {ss}",strat(s_v11,filt=lambda r,ss=ss:r['ss']==ss))
for ss in sorted({r['ss'] for r in R}):
    summarize(f"Poisson50/50 {ss}",strat(s_pois(0.03,0.5),filt=lambda r,ss=ss:r['ss']==ss))
json.dump([x for x in res if x],open('resultado_ou25.json','w'),indent=1,ensure_ascii=False)
