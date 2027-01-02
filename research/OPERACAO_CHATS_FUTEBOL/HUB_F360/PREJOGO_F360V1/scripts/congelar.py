import json,csv,hashlib,datetime,collections,sys
pref=sys.argv[1]
d=json.load(open(pref+'.json'))
g={x['registro']:x for x in d['games']}
for x in d['games']:
    gaps=[v for v in (x['dias_ultimo_mandante'],x['dias_ultimo_visitante']) if v is not None]
    x['alerta_recencia']='SIM' if gaps and max(gaps)>21 else 'NAO'
for c in d['cells']:
    rec=g[c['registro']]['alerta_recencia']=='SIM'; c['prioridade']=''
    if c['sdd']=='OBSERVAR':
        if rec: c['sdd']='OBSERVAR_CONDICIONADO'; c['motivo']='recência incompleta na base; sem odd'
        if c['elite']=='SIM' and c['h123']==1 and not rec: c['status_cor']='🟡'; c['prioridade']='ELITE+H123'
        else: c['status_cor']='·'
now=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-3))).isoformat(timespec='seconds')
for c in d['cells']: c.update(congelado_brt=now,odd_print='N/D',ev='N/D',aposta_executada='NAO_ATRIBUIR')
for x in d['games']: x['congelado_brt']=now
for name,rs in [(pref+'_JOGOS.csv',d['games']),(pref+'_CELULAS.csv',d['cells'])]:
    with open(name,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
print(now,collections.Counter(c['sdd'] for c in d['cells']),'elite',sum(c['elite']=='SIM' for c in d['cells']))
for n in [pref+'_JOGOS.csv',pref+'_CELULAS.csv']: print(hashlib.sha256(open(n,'rb').read()).hexdigest(),n)
