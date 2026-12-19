import load,math,collections,random,json,sys
G=load.load('/home/claude/ext/mirror1')
K=20
def devig(a,b): return (1/a)/((1/a)+(1/b))
def pois_cdf(k,l): return sum(math.exp(-l)*l**i/math.factorial(i) for i in range(k+1))
hist=collections.defaultdict(list)  # (lg,ss,team)-> list of game dicts (prior)
team_all=collections.defaultdict(list) # (lg,team) -> games across seasons for poisson
league_hist=collections.defaultdict(list)
rows=[]
for g in G:
    tot=g['fthg']+g['ftag']
    kh=(g['lg'],g['ss'],g['h']); ka=(g['lg'],g['ss'],g['a'])
    hh=hist[kh][-5:]; ha=hist[ka][-5:]
    rec=dict(lg=g['lg'],ss=g['ss'],date=str(g['date']),h=g['h'],a=g['a'],tot=tot,ht=(g['hthg']+g['htag']) if g['hthg'] is not None else None,
             cor=(g['hc']+g['ac']) if g['hc'] is not None else None,
             sh=(g['hs']+g['as_']) if g['hs'] is not None else None, sot=(g['hst']+g['ast']) if g['hst'] is not None else None,
             o=g['o'],u=g['u'],oc=g['oc'],uc=g['uc'],poc=g['poc'],puc=g['puc'],mo=g['mo'],mu=g['mu'],aoc=g['aoc'],auc=g['auc'])
    if len(hh)==5 and len(ha)==5:
        H=hh+ha
        rec['n10']=[x['tot'] for x in H]
        rec['n10_ht']=[x['ht'] for x in H]
        rec['n10_cor']=[x['cor'] for x in H]
        rec['n10_sh']=[x['sh'] for x in H]
        rec['n10_sot']=[x['sot'] for x in H]
    # poisson: exp-weighted last 20 league games per team (cross season), half-life 10 games
    def rates(team,venue_home):
        L=team_all[(g['lg'],team)][-20:]
        if len(L)<8: return None
        w=[0.5**((len(L)-1-i)/10) for i in range(len(L))]
        gf=sum(wi*(x['gf']) for wi,x in zip(w,L))/sum(w); ga=sum(wi*(x['ga']) for wi,x in zip(w,L))/sum(w)
        return gf,ga
    LH=league_hist[g['lg']][-600:]
    if len(LH)>200:
        mh=sum(x[0] for x in LH)/len(LH); ma=sum(x[1] for x in LH)/len(LH)
        rh=rates(g['h'],1); ra=rates(g['a'],0)
        if rh and ra:
            m=(mh+ma)/2
            lh=mh*(rh[0]/m)*(ra[1]/m); la=ma*(ra[0]/m)*(rh[1]/m)
            rec['p_pois_over']=1-pois_cdf(2,lh+la); rec['lam']=lh+la
    rows.append(rec)
    hist[kh].append(rec); hist[ka].append(rec)
    team_all[(g['lg'],g['h'])].append(dict(gf=g['fthg'],ga=g['ftag'])); team_all[(g['lg'],g['a'])].append(dict(gf=g['ftag'],ga=g['fthg']))
    league_hist[g['lg']].append((g['fthg'],g['ftag']))
json.dump(rows,open('rows.json','w'))
print(len(rows), sum('n10' in r for r in rows), sum('p_pois_over' in r for r in rows))
