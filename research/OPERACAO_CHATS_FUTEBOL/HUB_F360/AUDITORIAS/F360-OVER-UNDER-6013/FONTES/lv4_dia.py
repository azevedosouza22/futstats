"""F360 LV4/Elite — reprodução Python da grade analyzeV4Fixture (radarV4LabToday.ts 6ef66d14).
Uso: python3 -I lv4_dia.py BASE.csv FIXTURES.json OUT_PREFIX
Não consulta resultado do jogo alvo; usa só jogos com data < data do jogo."""
import csv, json, sys, hashlib, datetime, statistics

base_path, fx_path, out = sys.argv[1], sys.argv[2], sys.argv[3]
rows = list(csv.DictReader(open(base_path, encoding='utf-8-sig')))
ALIAS = {'Brasileirão': 'Brasileirão Série A 2026', 'Argentina': 'Primera División Argentina 2026',
         'Bundesliga': 'Bundesliga 2026/27', 'Eliteserien': 'Eliteserien Noruega 2026',
         'La Liga': 'La Liga espanhola 2026/27', 'Ligue 1': 'Ligue 1 francesa 2026/27', 'MLS': 'MLS 2026',
         'Premier League': 'Premier League inglesa 2026/27', 'Saudi Pro League': 'Saudi Pro League 2026/27',
         'Serie A italiana': 'Serie A italiana 2026/27'}
LINES = {'FT': {'Finalizações': [20.5, 22.5, 24.5, 26.5], 'Escanteios': [6.5, 7.5, 8.5, 9.5],
                'Chutes no gol': [5.5, 6.5, 7.5, 8.5], 'Gols': [1.5, 2.5, 3.5]},
         '1T': {'Finalizações': [8.5, 10.5, 12.5], 'Escanteios': [2.5, 3.5, 4.5, 5.5],
                'Chutes no gol': [2.5, 3.5, 4.5], 'Gols': [.5, 1.5, 2.5]},
         '2T': {'Finalizações': [9.5, 11.5, 13.5], 'Escanteios': [2.5, 3.5, 4.5, 5.5],
                'Chutes no gol': [2.5, 3.5, 4.5], 'Gols': [.5, 1.5, 2.5]}}
COL = {'Gols': 'gols', 'Finalizações': 'finalizacoes', 'Chutes no gol': 'chutes_no_alvo', 'Escanteios': 'escanteios'}
SUF = {'FT': 'jogo', '1T': '1t', '2T': '2t'}
MARKETS = ['Finalizações', 'Escanteios', 'Chutes no gol', 'Gols']


def num(v):
    try:
        f = float(v)
        return f if f >= 0 else None
    except Exception:
        return None


def tot(r, m, p):
    a = num(r[f'{COL[m]}_mandante_{SUF[p]}']); b = num(r[f'{COL[m]}_visitante_{SUF[p]}'])
    return None if a is None or b is None else a + b


byid = {}
for r in rows:
    c = ALIAS.get(r['competicao'], r['competicao'])
    if r['id_fonte'] not in byid:
        byid[r['id_fonte']] = dict(r, liga=c)
data = list(byid.values())
fixtures = json.load(open(fx_path))
cells, games = [], []
for fx in fixtures:
    liga, date, H, A = fx['liga'], fx['data'], fx['mandante_base'], fx['visitante_base']
    prior = sorted([r for r in data if r['liga'] == liga and r['data'] < date], key=lambda r: (r['data'], r['id_fonte']))
    HS, AS = set(H.split('|')), set(A.split('|'))
    lh = [r for r in prior if HS & {r['mandante'], r['visitante']}][-5:]
    la = [r for r in prior if AS & {r['mandante'], r['visitante']}][-5:]
    hist = list({r['id_fonte']: r for r in lh + la}.values())
    d0 = datetime.date.fromisoformat(date)
    gap = lambda rr: (d0 - datetime.date.fromisoformat(rr[-1]['data'])).days if rr else None
    g = dict(registro=fx['registro'], jogo=f"{fx['mandante']} × {fx['visitante']}", liga=liga, data=date,
             hora_brt=fx['hora_brt'], n_mandante=len(lh), n_visitante=len(la), ids_distintos=len(hist),
             ultimo_jogo_mandante=lh[-1]['data'] if lh else '', ultimo_jogo_visitante=la[-1]['data'] if la else '',
             dias_ultimo_mandante=gap(lh), dias_ultimo_visitante=gap(la),
             historico_ids='|'.join(r['id_fonte'] for r in hist))
    ok = len(lh) == 5 and len(la) == 5 and len(hist) >= 8
    g['status'] = 'PRONTO' if ok else 'ABSTER_HISTORICO_INSUFICIENTE'
    games.append(g)
    for p in ['FT', '1T', '2T']:
        for m in MARKETS:
            c = dict(registro=fx['registro'], jogo=g['jogo'], liga=liga, data=date, hora_brt=fx['hora_brt'],
                     periodo=p, mercado=m, direcao='Over', linha='', acima='', observados='', media='', margem='',
                     tipo='', elite='NAO', h1='', h2='', h3='', h123='', status_cor='⚪', sdd='ABSTER', motivo='')
            if not ok:
                c['motivo'] = 'histórico insuficiente'; cells.append(c); continue
            vs = [tot(r, m, p) for r in hist]; obs = [v for v in vs if v is not None]
            if len(obs) < 8:
                c['motivo'] = 'estatística ausente (<8)'; cells.append(c); continue
            mean = round(sum(obs) / len(obs), 1)
            ch = [l for l in LINES[p][m] if sum(v > l for v in obs) / len(obs) >= .7]
            c.update(observados=len(obs), media=mean)
            if not ch:
                c['motivo'] = 'nenhuma linha ≥70%'; cells.append(c); continue
            L = ch[-1]; ov = sum(v > L for v in obs); marg = round(mean - L, 1)
            elite = ov / len(obs) >= .9 and marg >= .8
            h1 = g['dias_ultimo_mandante'] <= 21 and g['dias_ultimo_visitante'] <= 21
            sup = lambda rr: sum((tot(r, m, p) or -1) > L for r in rr)
            h2 = sup(lh) >= 3 and sup(la) >= 3
            h3 = (mean - L) / L >= .10
            c.update(linha=L, acima=f'{ov}/{len(obs)}', margem=marg, tipo='ELITE' if elite else 'LV4',
                     elite='SIM' if elite else 'NAO', h1=int(h1), h2=int(h2), h3=int(h3), h123=int(h1 and h2 and h3),
                     status_cor='🟡', sdd='OBSERVAR', motivo='sem odd: EV N/D')
            cells.append(c)
json.dump({'games': games, 'cells': cells}, open(out + '.json', 'w'), ensure_ascii=False, indent=1)
for name, rs in [('_JOGOS.csv', games), ('_CELULAS.csv', cells)]:
    with open(out + name, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rs[0])); w.writeheader(); w.writerows(rs)
print(json.dumps(games, ensure_ascii=False, indent=0))
