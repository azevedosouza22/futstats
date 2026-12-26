"""IND-F360-v1.1-F — regras conservadoras (calibração 3,0 pp) sobre a saída do IND-F360-v1 (CSV padrão H360)."""
import csv,sys
src=sys.argv[1]; CAL=float(sys.argv[2]) if len(sys.argv)>2 else 0.03
R=[r for r in csv.DictReader(open(src,encoding='utf-8-sig')) if r['odds_snapshot'] not in ('N/D','')]
# overround por mercado/linha
pair={}
for r in R: pair.setdefault((r['game'],r['market'],r['line']),{})[r['direction']]=float(r['odds_snapshot'])
out=[]
for r in R:
    o=float(r['odds_snapshot']); p=float(r['p_ind_v1'])-CAL; ev=p*o-1
    pr=pair[(r['game'],r['market'],r['line'])]; over=(sum(1/x for x in pr.values())-1) if len(pr)==2 else None
    proib = r['market'].startswith('Gols') and r['direction']=='Acima' and float(r['line'])==0.5
    ok = 1.40<=o<=2.00 and p>=0.58 and ev>=0.05 and not proib
    out.append(dict(r,p_cal=round(p,3),ev_cal=round(ev,3),overround=round(over,3) if over is not None else '',elegivel_v11='SIM' if ok else 'NAO'))
el=sorted([x for x in out if x['elegivel_v11']=='SIM'],key=lambda x:-x['p_cal'])
pick=[];jogos=set()
for x in el:
    if x['game'] in jogos: continue
    pick.append(x);jogos.add(x['game'])
    if len(pick)==2: break
for x in out: x['pick_do_dia']='SIM' if x in pick else 'NAO'
with open(src.replace('.csv','_v11.csv'),'w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
print('elegiveis',len(el))
for x in el: print(('PICK ' if x in pick else '     ')+x['start_brt'],x['game'],'|',x['market'],x['direction'],x['line'],'@',x['odds_snapshot'],'pcal',x['p_cal'],'ev',x['ev_cal'],'or',x['overround'])
