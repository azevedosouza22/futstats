import csv,glob,datetime,os
LIGAS={'E0':'Premier League','SP1':'La Liga','I1':'Serie A','D1':'Bundesliga','F1':'Ligue 1','P1':'Liga Portugal','T1':'Super Lig','N1':'Eredivisie'}
def f(x):
    try: return float(x)
    except: return None
def load(root):
    out=[]
    for path in sorted(glob.glob(os.path.join(root,'data/fd/*/*.csv'))):
        lg=os.path.basename(path)[:-4]; ss=path.split('/')[-2]
        if lg not in LIGAS: continue
        for r in csv.DictReader(open(path,encoding='utf-8-sig',errors='replace')):
            if not r.get('HomeTeam') or f(r.get('FTHG')) is None: continue
            d=r['Date']; fmt='%d/%m/%Y' if len(d.split('/')[-1])==4 else '%d/%m/%y'
            g=dict(lg=lg,ss=ss,date=datetime.datetime.strptime(d,fmt).date(),h=r['HomeTeam'],a=r['AwayTeam'],
                   fthg=f(r['FTHG']),ftag=f(r['FTAG']),hthg=f(r.get('HTHG')),htag=f(r.get('HTAG')),
                   hc=f(r.get('HC')),ac=f(r.get('AC')),hs=f(r.get('HS')),as_=f(r.get('AS')),hst=f(r.get('HST')),ast=f(r.get('AST')),
                   o=f(r.get('B365>2.5')),u=f(r.get('B365<2.5')),oc=f(r.get('B365C>2.5')),uc=f(r.get('B365C<2.5')),
                   po=f(r.get('P>2.5')),pu=f(r.get('P<2.5')),poc=f(r.get('PC>2.5')),puc=f(r.get('PC<2.5')),
                   mo=f(r.get('Max>2.5')),mu=f(r.get('Max<2.5')),ao=f(r.get('Avg>2.5')),au=f(r.get('Avg<2.5')),
                   aoc=f(r.get('AvgC>2.5')),auc=f(r.get('AvgC<2.5')))
            out.append(g)
    out.sort(key=lambda g:(g['date'],g['lg'],g['h']))
    return out
