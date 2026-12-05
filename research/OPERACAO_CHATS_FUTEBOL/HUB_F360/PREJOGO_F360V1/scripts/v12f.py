"""F360 v1.2-F — odd mínima por sinal (calibração empírica k/10 -> taxa real).
Uso: python3 -I v12f.py BASE.csv FIXTURES.json CALIBRACAO_V12F.json OUT.csv [ODDS.json]
Mercados: Escanteios FT/1T/2T e Gols 1T/2T (Gols FT excluído: mercado eficiente no backtest).
Regra: k>=7/10 na direção; p_cal = p_real - 0.03; odd_min = 1/p_cal; aposta se 1.40<=odd<=2.00 e odd>=odd_min.
Proibido: Gols Mais de 0,5. Pick: até 2, jogos diferentes, maior EV_cal."""
import csv,json,sys,datetime
base,fxp,calp,out=sys.argv[1:5]; oddsp=sys.argv[5] if len(sys.argv)>5 else None
exec(open('lv4_dia.py').read().split('byid = {}')[0].split("base_path, fx_path, out = sys.argv[1], sys.argv[2], sys.argv[3]")[1].replace("rows = list(csv.DictReader(open(base_path, encoding='utf-8-sig')))",""),globals())
rows=list(csv.DictReader(open(base,encoding='utf-8-sig')))
CAL=json.load(open(calp))
byid={}
for r in rows:
    if r['id_fonte'] not in byid: byid[r['id_fonte']]=dict(r,liga=ALIAS.get(r['competicao'],r['competicao']))
data=list(byid.values())
SET={('Escanteios','FT'):[7.5,8.5,9.5,10.5,11.5],('Escanteios','1T'):[2.5,3.5,4.5,5.5],('Escanteios','2T'):[3.5,4.5,5.5,6.5],
     ('Gols','1T'):[0.5,1.5],('Gols','2T'):[0.5,1.5,2.5]}
odds={}
if oddsp:
    for o in json.load(open(oddsp)): odds[(o['registro'],o['mercado'],o['periodo'],float(o['linha']))]=o
res=[]; now=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-3))).isoformat(timespec='seconds')
for fx in json.load(open(fxp)):
    liga,date=fx['liga'],fx['data']
    prior=sorted([r for r in data if r['liga']==liga and r['data']<date],key=lambda r:(r['data'],r['id_fonte']))
    HS,AS=set(fx['mandante_base'].split('|')),set(fx['visitante_base'].split('|'))
    lh=[r for r in prior if HS&{r['mandante'],r['visitante']}][-5:]; la=[r for r in prior if AS&{r['mandante'],r['visitante']}][-5:]
    hist=list({r['id_fonte']:r for r in lh+la}.values())
    if len(lh)<5 or len(la)<5 or len(hist)<8: continue
    for (m,p),lines in SET.items():
        vals=[v for v in (tot(r,m,p) for r in hist) if v is not None]
        if len(vals)<8: continue
        for L in lines:
            for d in ('Acima','Abaixo'):
                if m=='Gols' and d=='Acima' and L==0.5: continue
                k=sum(1 for v in vals if (v>L if d=='Acima' else v<L)); k10=round(k*10/len(vals))
                if k10<7: continue
                c=CAL[f"{m}|{p}|{L}|{d}|{k10}"]; pc=c['p']-0.03; omin=1/pc
                if omin>2.00: continue
                row=dict(registro=fx['registro'],jogo=f"{fx['mandante']} × {fx['visitante']}",hora_brt=fx['hora_brt'],mercado=m,periodo=p,linha=L,
                         direcao='Mais de' if d=='Acima' else 'Menos de',historico=f"{k}/{len(vals)}",p_real=c['p'],base_liga=c['base'],n_calib=c['n'],
                         p_cal=round(pc,4),odd_min=round(max(omin,1.40),2),odd_stake='',ev_cal='',status='AGUARDANDO_ODD',congelado_brt=now,modelo='F360 v1.2-F')
                o=odds.get((fx['registro'],m,p,L))
                if o:
                    od=o['odd_acima'] if d=='Acima' else o['odd_abaixo']; row['odd_stake']=od; row['ev_cal']=round(pc*od-1,4)
                    row['status']='APROVADA' if (1.40<=od<=2.00 and od>=omin) else 'ABSTER'
                res.append(row)
# pick
ap=sorted([r for r in res if r['status']=='APROVADA'],key=lambda r:-r['ev_cal']); used=set(); pk=0
for r in ap:
    if r['registro'] in used or pk>=2: r['status']='APROVADA_FORA_PICK'; continue
    r['status']='PICK_DO_DIA'; used.add(r['registro']); pk+=1
# keep best line per market/period/direction when no odds (lowest odd_min = most likely)
w=csv.DictWriter(open(out,'w',newline='',encoding='utf-8'),list(res[0].keys()) if res else ['registro']); w.writeheader(); w.writerows(res)
for r in res: print(r['jogo'],r['mercado'],r['periodo'],r['direcao'],r['linha'],r['historico'],r['p_real'],'odd_min',r['odd_min'],r['odd_stake'],r['status'])
