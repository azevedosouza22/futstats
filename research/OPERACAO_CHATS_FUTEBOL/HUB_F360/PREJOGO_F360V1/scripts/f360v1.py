"""IND-F360-v1: padrão H360 (de-vig 2 vias + taxa histórica últimos 5+5 + shrinkage K=20)."""
import os
SRC=os.environ.get('F360_SRC','odds: Stake via Chrome')
import csv, json, sys, datetime
base, fxjson, odds_path, out = sys.argv[1:5]
K = 20
rows = list(csv.DictReader(open(base, encoding='utf-8-sig')))
ALIAS = {'Brasileirão': 'Brasileirão Série A 2026', 'Argentina': 'Primera División Argentina 2026',
         'Bundesliga': 'Bundesliga 2026/27', 'Eliteserien': 'Eliteserien Noruega 2026',
         'La Liga': 'La Liga espanhola 2026/27', 'Ligue 1': 'Ligue 1 francesa 2026/27', 'MLS': 'MLS 2026',
         'Premier League': 'Premier League inglesa 2026/27', 'Saudi Pro League': 'Saudi Pro League 2026/27',
         'Serie A italiana': 'Serie A italiana 2026/27'}
COL = {'Gols': 'gols', 'Finalizações': 'finalizacoes', 'Chutes no gol': 'chutes_no_alvo', 'Escanteios': 'escanteios'}
SUF = {'FT': 'jogo', '1T': '1t', '2T': '2t'}
byid = {}
for r in rows:
    byid.setdefault(r['id_fonte'], dict(r, liga=ALIAS.get(r['competicao'], r['competicao'])))
data = list(byid.values())
fx = {f['registro']: f for f in json.load(open(fxjson))}
odds = json.load(open(odds_path))
def num(v):
    try: f = float(v); return f if f >= 0 else None
    except: return None
out_rows = []; n = 0
for o in odds:
    f = fx[o['registro']]
    prior = sorted([r for r in data if r['liga'] == f['liga'] and r['data'] < f['data']], key=lambda r: (r['data'], r['id_fonte']))
    hist = {}
    for t in (f['mandante_base'], f['visitante_base']):
        ts = set(t.split('|'))
        for r in [r for r in prior if ts & {r['mandante'], r['visitante']}][-5:]: hist[r['id_fonte']] = r
    vals = []
    for r in hist.values():
        a = num(r[f"{COL[o['mercado']]}_mandante_{SUF[o['periodo']]}"]); b = num(r[f"{COL[o['mercado']]}_visitante_{SUF[o['periodo']]}"])
        if a is not None and b is not None: vals.append(a + b)
    imp_o, imp_u = 1 / o['odd_acima'], 1 / o['odd_abaixo']
    for d, odd, imp in (('Acima', o['odd_acima'], imp_o), ('Abaixo', o['odd_abaixo'], imp_u)):
        n += 1
        pm = imp / (imp_o + imp_u)
        hits = sum((v > o['linha']) if d == 'Acima' else (v < o['linha']) for v in vals)
        hr = hits / len(vals); pind = (hits + K * pm) / (len(vals) + K)
        edge = (pind - pm) * 100; ev = pind * odd - 1
        full = len(vals) >= 10 and len(hist) >= 8
        if ev >= .08 and edge >= 8 and odd <= 2.20 and full: st = 'SELECIONAR_PESQUISA'
        elif ev > .03: st = 'DECIDIR_OBSERVAR'
        else: st = 'ABSTER'
        out_rows.append(dict(analysis_id=f"F360v1-{f['data'].replace('-','')}-{n:03d}", project='F360', event_date_brt=f['data'],
            game=f"{f['mandante']} × {f['visitante']}", start_brt=f['hora_brt'], athlete='EQUIPES (total do jogo)',
            market=f"{o['mercado']} {o['periodo']}", line=o['linha'], direction=d, odds_snapshot=odd,
            p_market_devig=round(pm, 3), games_used=len(vals), hit_rate_dir=round(hr, 2), p_ind_v1=round(pind, 3),
            edge_pp=round(edge, 1), ev_per_unit=round(ev, 3), avg_toi='N/A', sdd_status=st,
            model_version='IND-F360-v1 (CP17 ultimos 5+5 jogos, K=20)', pregame_timestamp=o['snapshot_brt'],
            source=SRC+'; historico: CP17 Flashscore', execution_proven='NAO', paper_result='PENDENTE'))
with open(out, 'w', encoding='utf-8-sig', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(out_rows[0])); w.writeheader(); w.writerows(out_rows)
for r in out_rows: print(r['market'], r['line'], r['direction'], r['odds_snapshot'], r['p_market_devig'], r['hit_rate_dir'], r['p_ind_v1'], r['edge_pp'], r['ev_per_unit'], r['sdd_status'])
