import pathlib,json,csv,datetime,hashlib,unicodedata,collections,sys
P=pathlib.Path(__file__).parent;O=P/'out';S=P/'source'
def rd(p):return list(csv.DictReader(open(p,encoding='utf-8-sig')))
def write(n,rows,fields=None):
 with open(O/n,'w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=fields or list(rows[0]));w.writeheader();w.writerows(rows)
base=rd(S/'BASE_EXPERIMENTAL_CP18_5879_55COL.csv');byid={r['id_fonte']:r for r in base};frozen=rd(S/'DECISOES_408_CONGELADAS.csv');games=json.load(open(S/'AGENDA_34.json'));raw=[]
for f in sorted(O.glob('LOTE_*.json')):raw+=json.load(open(f))
assert len({r['id'] for r in raw})==len(raw)
def norm(s):return ''.join(c for c in unicodedata.normalize('NFD',s.lower()) if unicodedata.category(c)!='Mn')
aliases={'Al Nassr Riyadh':'Al Nassr'}
comps={'Saudi':'Saudi Pro League 2026/27','Espanha':'La Liga espanhola 2026/27','Franca':'Ligue 1 francesa 2026/27','Inglaterra':'Premier League inglesa 2026/27','Italia':'Serie A italiana 2026/27','Portugal':'Liga Portugal 2026/27','Argentina':'Primera División Argentina 2026','Alemanha':'Bundesliga 2026/27','Turquia':'Super Lig Turquia 2026/27','Holanda':'Eredivisie Holanda 2026/27'}
metrics=['gols','finalizacoes','chutes_no_alvo','escanteios'];marketmap=dict(zip(['Gols','Finalizações','Chutes no gol','Escanteios'],metrics));ps=['jogo','1t','2t'];records=[];recovered={};invalid=[];duplicates=[]
for j in raw:
 h=aliases.get(j['home'],j['home']);a=j['away'];gs=[g for g in games if norm(g['mandante'])==norm(h) and norm(g['visitante'])==norm(a)]
 assert len(gs)==1,(h,a)
 g=gs[0];vals=j['values'];errors=[]
 if j.get('extra'):errors.append('PRORROGACAO_EXIGE_SEPARACAO')
 if len(vals)!=3 or any(len(v)!=8 for v in vals):errors.append('CAMPOS_AUSENTES')
 elif not all(isinstance(x,int) and x>=0 for v in vals for x in v):errors.append('CAMPOS_NAO_NUMERICOS')
 else:
  if any(vals[0][i]!=vals[1][i]+vals[2][i] for i in range(8)):errors.append('SOMA_PERIODOS')
  if any(v[4]>v[2] or v[5]>v[3] for v in vals):errors.append('ALVO_SUPERA_FINALIZACOES')
 if errors:invalid.append({'id':j['id'],'jogo_key':g['key'],'errors':errors});continue
 dt=datetime.datetime.strptime(j['date'],'%d.%m.%Y %H:%M');assert dt.date().isoformat()=='2026-12-12'
 stem,q=j['url'].split('?');urls=[stem+'resumo/estatisticas/'+x+'/?'+q for x in ['total','1o-tempo','2o-tempo']]
 r={k:'' for k in base[0]};r.update(id_fonte=j['id'],tipo_amostra='BASE_EXPERIMENTAL_F360_PESQUISA',equipe_amostra='N/D',competicao=comps[j['league']],data=dt.date().isoformat(),data_titulo_fonte=j.get('title_date','N/D'),hora_exibida_fonte=dt.strftime('%H:%M'),fuso_horario_fonte='America/Sao_Paulo',divergencia_data='N/D' if not j.get('title_date') else str(j['title_date']!=dt.date().isoformat()).lower(),mandante=j['home'],visitante=j['away'],fonte='Flashscore visual/DOM — recuperação12DEZ',url_fonte=urls[0],url_fonte_1t=urls[1],url_fonte_2t=urls[2],url_fonte_gols_por_tempo=j['url'],sofascore_status='NAO_CONSULTADO',observacoes='Abas FT/1T/2T lidas individualmente; gols nos cabeçalhos do sumário.Valores em abas individuais; FT90 de Rosario calculado e identificado nas observações; sem fonte alternativa; consultaUTC '+j['at']+'. '+j.get('note',''))
 for i,p in enumerate(ps):
  for k,m in enumerate(metrics):
   hv,av=vals[i][2*k:2*k+2]
   for side,value in [('mandante',hv),('visitante',av),('total',hv+av)]:r[f'{m}_{side}_{p}']=str(value)
 recovered[g['key']]=r;records.append(r)
 if j['id'] in byid:
  dif=[k for k in r if any(k.startswith(m+'_') for m in metrics) and byid[j['id']][k]!=r[k]];duplicates.append({'id':j['id'],'divergences':dif})
  if dif:invalid.append({'id':j['id'],'errors':['DUPLICADO_CONFLITANTE'],'fields':dif})
new=[r for r in records if r['id_fonte'] not in byid]
audit=[]
for x in frozen:
 r=recovered.get(x['jogo_key']);line=None if x['linha']=='N/D' else float(x['linha']);period={'FT':'jogo','1T':'1t','2T':'2t'}[x['periodo']];metric=marketmap[x['mercado']];h=int(r[f'{metric}_mandante_{period}']) if r else None;a=int(r[f'{metric}_visitante_{period}']) if r else None;total=h+a if r else None
 result='ABSTER' if line is None else 'N_D' if total is None else 'ACERTO' if (total>line if x['direcao']=='Over' else total<line) else 'VOID' if total==line else 'ERRO'
 audit.append(x|{'jogo_id_flashscore':r['id_fonte'] if r else 'N/D','data_real':r['data'] if r else 'N/D','mandante_real':h,'visitante_real':a,'total_real':total,'resultado':result,'simbolo':{'ACERTO':'🟢','ERRO':'🔴','N_D':'🟡','ABSTER':'⚪','VOID':'🔵'}[result],'qualidade_resultado':('FT90_DERIVADO_1T_MAIS_2T_CONFERIDO_SEM_PRORROGACAO' if r['id_fonte']=='zwUtdXmo' and period=='jogo' else 'FLASHScore_DIRETO') if r else 'PENDENTE','fonte':r['url_fonte' if period=='jogo' else 'url_fonte_'+period] if r else 'N/D','tipo':'ELITE_DOCUMENTAL' if x['elite_original']=='SIM' else 'LV4_CONVENCIONAL','classe_temporal':'ESTUDO_DOCUMENTAL_BLOQUEADO_RECENCIA','aposta_comprovada':'NAO_LOCALIZADA'})
write('DADOS_RECUPERADOS_20261212_55COL.csv',records,list(base[0]));write('AUDITORIA_408_FINAL.csv',audit);write('BASE_EXPERIMENTAL_F360_RECUP12DEZ_'+str(len(base)+len(new))+'_55COL.csv',base+new,list(base[0]))
cp={'registro_id':'F360-POS-20261212-RECUP-WORK','status':'CONCLUIDO' if len(records)==34 else 'PARCIAL','consulta_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'base_origem':5879,'base_total':len(base)+len(new),'novos':len(new),'jogos_recuperados':len(records),'esperados':34,'valores_individuais':len(records)*24,'esperados_valores':816,'counts':dict(collections.Counter(r['resultado'] for r in audit)),'invalid':invalid,'duplicates':duplicates,'completed_ids':[r['id_fonte'] for r in records],'remaining':[g for g in games if g['key'] not in recovered],'frozen_study_sha256':hashlib.sha256((S/'PREJOGO_ESTUDOS__F360-ESTUDO-20261212-CP18-RECENCIA.md').read_bytes()).hexdigest(),'base_sha256':hashlib.sha256((O/('BASE_EXPERIMENTAL_F360_RECUP12DEZ_'+str(len(base)+len(new))+'_55COL.csv')).read_bytes()).hexdigest(),'merge':False,'deploy':False,'models_changed':False,'base_CP18_preserved':True,'preliminary_provided_by_user':{'evaluated':153,'hits':108,'errors':45,'pending':201,'pending_by_market':{'Finalizações':68,'Chutes no gol':66,'Escanteios':65,'Gols':2}},'preliminary_cell_file_found':False}
(O/'CHECKPOINT_FINAL.json').write_text(json.dumps(cp,ensure_ascii=False,indent=2));print(json.dumps({'recovered':len(records),'values':len(records)*24,'base_total':len(base)+len(new),'counts':cp['counts'],'invalid':invalid},ensure_ascii=False))
