import csv,json,pathlib,collections,math,hashlib,datetime
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=pathlib.Path(__file__).parent;O=P/'out';S=P/'source'
def rd(p):return list(csv.DictReader(open(p,encoding='utf-8-sig')))
def wr(name,rows):
 with open(O/name,'w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
a=rd(O/'AUDITORIA_408_FINAL.csv');f=rd(S/'DECISOES_408_CONGELADAS.csv');d=rd(O/'DADOS_RECUPERADOS_20261212_55COL.csv');b=rd(O/'BASE_EXPERIMENTAL_F360_RECUP12DEZ_5913_55COL.csv');old=rd(S/'BASE_EXPERIMENTAL_CP18_5879_55COL.csv')
assert len(a)==408 and len(d)==34 and len(b)==5913 and b[:5879]==old
assert all(all(x[k]==y[k] for k in y) for x,y in zip(a,f))
assert len({x['id_fonte'] for x in b})==5913 and all(len(x)==55 for x in b)
assert sum(x['resultado'] in ['ACERTO','ERRO'] for x in a)==354
def stats(rows):
 c=collections.Counter(x['resultado'] for x in rows);h,e=c['ACERTO'],c['ERRO'];n=h+e
 if n:
  z=1.959963984540054;p=h/n;den=1+z*z/n;cen=(p+z*z/(2*n))/den;delta=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
 else:p=cen=delta=None
 return dict(acertos=h,erros=e,n=n,taxa_pct=round(p*100,4) if n else '',ic95_inferior=round((cen-delta)*100,4) if n else '',ic95_superior=round((cen+delta)*100,4) if n else '',nd=c['N_D'],abster=c['ABSTER'],void=c['VOID'])
scopes={'LV4_TOTAL':a,'LV4_CONVENCIONAL':[x for x in a if x['elite_original']=='NAO'],'ELITE':[x for x in a if x['elite_original']=='SIM']}
rank=[]
for scope,rows in scopes.items():
 for m in ['TODOS','Gols','Finalizações','Chutes no gol','Escanteios']:
  for per in ['TODOS','FT','1T','2T']:
   for side in ['TODOS','Over','Under']:
    subset=[x for x in rows if (m=='TODOS' or x['mercado']==m) and (per=='TODOS' or x['periodo']==per) and (side=='TODOS' or x['direcao']==side)]
    rank.append(dict(grupo=scope,mercado=m,periodo=per,direcao=side,**stats(subset),ic_metodo='Wilson95_descritivo_sinais_correlacionados'))
rank.sort(key=lambda x:(x['grupo'],x['periodo'],x['direcao'],-float(x['taxa_pct'] or -1),-x['n'],x['mercado']))
wr('RANKING_MERCADOS.csv',rank)
game=[]
for k in dict.fromkeys(x['jogo_key'] for x in a):
 r=[x for x in a if x['jogo_key']==k];game.append(dict(jogo_key=k,mandante=r[0]['mandante_original'],visitante=r[0]['visitante_original'],id=r[0]['jogo_id_flashscore'],**stats(r)))
wr('DESEMPENHO_POR_JOGO.csv',game)
plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False})
fig,axs=plt.subplots(1,3,figsize=(19,6.3),sharex=True)
for ax,scope,title in zip(axs,scopes,['LV4 total (inclui Elite)','LV4 convencional','Elite documental']):
 rows=sorted([r for r in rank if r['grupo']==scope and r['periodo']=='TODOS' and r['direcao']=='TODOS' and r['mercado']!='TODOS' and r['n']],key=lambda r:-r['taxa_pct'])
 for i,r in enumerate(rows):
  v=r['taxa_pct'];ax.barh(i,v,color='#229966' if v>=70 else '#cc5555',alpha=.85)
  ax.errorbar(v,i,xerr=[[v-r['ic95_inferior']],[r['ic95_superior']-v]],fmt='o',color='#172d41',capsize=4)
  ax.text(2,i,f"{v:.1f}% · {r['acertos']}A/{r['erros']}E · n={r['n']}",va='center',fontsize=10,color='white',weight='bold')
 ax.set_yticks(range(len(rows)),[r['mercado'] for r in rows]);ax.invert_yaxis();ax.set_xlim(0,102);ax.axvline(70,ls='--',color='#555',alpha=.6);ax.set_title(title);ax.set_xlabel('Acertos (%) · barras: IC95% Wilson')
fig.suptitle('F360 · fechamento documental de 12/12/2026',fontsize=19,weight='bold')
fig.text(.02,.025,'354 sinais avaliados · 34 jogos · 54 ABSTER · referência tracejada: 70% (não é ponto de equilíbrio).\nSinais do mesmo jogo são dependentes; IC Wilson é descritivo. Sem odds/ROI ou homologação prospectiva.',fontsize=11)
fig.tight_layout(rect=[0,.12,1,.92]);fig.savefig(O/'RANKING_HORIZONTAL_20261212.png',dpi=180);fig.savefig(O/'RANKING_HORIZONTAL_20261212.svg');plt.close(fig)
cp=json.load(open(O/'CHECKPOINT_FINAL.json'));cp.update(status='CONCLUIDO_DOCUMENTAL',pendentes_estatisticos=0,valores_leitura_direta=810,valores_ft90_derivados=6,ft90_derivado_id='zwUtdXmo',raw_120_and_extra_preserved=True,provenance_note='Rosario: gols90 diretos0-0; seis valores FT90 de shots/SOT/corners derivados de1T+2T e conferidos por120-ET.',apostas_reais_comprovadas_localizadas=0,roi=None,prospectiva_homologada=False,cp19_staging_preservado=True)
(O/'CHECKPOINT_FINAL.json').write_text(json.dumps(cp,ensure_ascii=False,indent=2))
valid={'status':'APROVADO_ESTRUTURAL_DOCUMENTAL','games':34,'values':816,'direct_values':810,'derived_FT90_values':6,'decisions':408,'signals':354,'elite_subset':35,'abstentions':54,'pending':0,'duplicate_new_ids':0,'existing_rows_preserved':5879,'new_rows':34,'total':5913,'columns':55,'period_checks':272,'team_total_checks':408,'source':'Flashscore visual/DOM','other_sources':'Nao necessarias; nao consultadas nesta recuperacao','conflicts':[{'id':'zwUtdXmo','issue':'Aba Jogo inclui120min','resolution':'FT90 soma1T2T, igual total120-ET; gols90 diretos; penaltis2-4 excluidos','derived':True}],'frozen_cells_unchanged':True,'no_new_forecasts':True,'models_changed':False,'merge':False,'deploy':False,'preliminary_153_cell_mapping_available':False,'hashes':{p.name:sha(p) for p in [S/'BASE_EXPERIMENTAL_CP18_5879_55COL.csv',S/'PREJOGO_ESTUDOS__F360-ESTUDO-20261212-CP18-RECENCIA.md',O/'DADOS_RECUPERADOS_20261212_55COL.csv',O/'AUDITORIA_408_FINAL.csv',O/'BASE_EXPERIMENTAL_F360_RECUP12DEZ_5913_55COL.csv']}}
(O/'VALIDACAO.json').write_text(json.dumps(valid,ensure_ascii=False,indent=2))
def table(rows):
 return '|Grupo/mercado/período|🟢|🔴|n|Taxa|IC95%|\n|---|---:|---:|---:|---:|---|\n'+'\n'.join(f"|{label}|{r['acertos']}|{r['erros']}|{r['n']}|{r['taxa_pct']}%|{r['ic95_inferior']}–{r['ic95_superior']}%|" for label,r in rows)+'\n'
report=['# F360 — fechamento definitivo documental de12/12/2026','',
'34 jogos recuperados no Flashscore em sete lotes.408 decisões originais preservadas:354 sinais avaliados,254 acertos,100 erros,54 ABSTER,zero N/D e zero VOID.Os35 Elite são subconjunto dos354; não somar novamente.201 pendências resolvidas e todos os354 sinais recalculados a partir das linhas congeladas.',
'',
'## Escopo e limites','',
'O estudo original está bloqueado por recência, sem odds e sem homologação TS. O resultado definitivo refere-se à apuração documental, não a validação prospectiva nem a apostas executadas. Nenhum modelo foi alterado. BaseCP18:5879 partidas, último registro29/11. Nova cópia:5913, com34 IDs novos de12/12. Isso não homologa cobertura integral das ligas ou lacunas entre as datas. CP19 staging e checkpoints anteriores preservados.',
'',
'## Resultados separados','',table([(k,stats(v)) for k,v in scopes.items()]),
'## Mercados e períodos','']
for scope,rows in scopes.items():
 report += ['### '+scope,'',table([(m+' / '+per,stats([x for x in rows if x['mercado']==m and x['periodo']==per])) for m in ['Gols','Finalizações','Chutes no gol','Escanteios'] for per in ['FT','1T','2T']])]
report += ['## Over e Under','',table([(k+' / Over',stats([x for x in v if x['direcao']=='Over'])) for k,v in scopes.items()]),'O estudo contém somente Over. Under: zero sinais; taxa e IC N/D. ABSTER permanece fora do denominador.',
'','## Proveniência e tempo regulamentar','',
'810 valores são leituras diretas das abas/cabeçalhos; seis valores FT90 de Rosario Central × River Plate foram calculados, explicitamente identificados. O jogo terminou0-0 após120min e2-4 nos pênaltis. FT90: finalizações8-16, no alvo1-6, escanteios1-4; 1T:6-10/0-3/1-2; 2T:2-6/1-3/0-2. Conferência independente aritmética: total120(10-22/2-8/2-7) menosET(2-6/1-2/1-3). Gols90:0-0 diretamente nos dois cabeçalhos. Campo neutro. Pênaltis excluídos.',
'Cada linha55col tem ID, data real, hora BRT e URLs dos períodos. LOTES preservam os valores observados e consultaUTC. Não houve conflito entre fontes, pois não foi necessária fonte complementar. A divergência120/90 foi resolvida e documentada, sem chamar FT90 calculado de leitura direta.',
'','## Comparação com o preliminar','',
'O usuário informou153 avaliados(108A45E),201pendentes. O arquivo com a identificação individual desses153 não foi localizado no HUB/Drive consultados. Revalidamos integralmente as408 células originais; não é possível atribuir correções específicas ao subconjunto preliminar sem esse mapa. A diferença agregada146acertos e55erros não deve ser interpretada como desempenho dos201 antes pendentes.',
'','## Apostas reais','',
'Nenhum bilhete comprovado de12/12 foi localizado nas referências consultadas. Quantidade executada, odds, stake, lucro e ROI:N/D. Zero SELECIONAR no estudo; sinais bloqueados/OBSERVAR não são apostas. Bilhetes de26/11 não pertencem a este fechamento.',
'','## Ranking e interpretação','',
'RANKING_MERCADOS.csv contém LV4 total, convencional e Elite por mercado/período/direção, inclusive grupos sem amostra. Gráfico horizontal ordenado por taxa; erros,n e IC95%Wilson. A linha70% é apenas referência visual, não break-even. Há dependência entre sinais do mesmo jogo e amostra pequena Elite; intervalos são descritivos e não demonstram superioridade ou lucro.',
'','## Por jogo','',
'|Confronto|🟢|🔴|ABSTER|','|---|---:|---:|---:|']
report += [f"|{r['mandante']} × {r['visitante']}|{r['acertos']}|{r['erros']}|{r['abster']}|" for r in game]
report+=['','## Reprodução e preservação','','parse_estudo.py preserva texto/linhas; consolidar.py integra por ID e confere somas; finalizar.py gera auditoria/ranking. Os5879 registros anteriores foram comparados campo a campo e preservados. SHA256 em VALIDACAO.json. Sem merge, deploy ou alteração em produção,659pessoais,Android,Radar eLV4/Elite.','']
(O/'RELATORIO_FINAL.md').write_text('\n'.join(report),encoding='utf-8')
state=json.load(open(S/'ESTADO_ATUAL.json'));state['as_of_date_brt']='2026-12-13';state['latest_postgame_12dec']={k:cp[k] for k in ['registro_id','status','base_origem','base_total','novos','jogos_recuperados','valores_individuais','counts','pendentes_estatisticos','prospectiva_homologada']};state['latest_postgame_12dec']['path']='POSJOGO/F360-POS-20261212-RECUP-WORK/RELATORIO_FINAL.md';state['latest_verified_postgame_imported_to_hub']=cp['registro_id'];state['latest_experimental_recovery_12dec']={'games':5913,'new':34,'source_cp18':5879,'coverage_homologated':False,'last_match_date':'2026-12-12','drive_folder':'https://drive.google.com/drive/folders/1-JMKYBDbJrTSNsVuUcAtufjtMjpL3zVh'}
(O/'ESTADO_ATUAL.json').write_text(json.dumps(state,ensure_ascii=False,indent=2))
idx=rd(S/'INDICE_REGISTROS.csv');idx.append(dict(zip(idx[0],['F360-POS-20261212-RECUP-WORK','POSJOGO','2026-12-12','gols_finalizacoes_chutes_no_gol_escanteios_FT_1T_2T','Flashscore_visual','FINAL_DOCUMENTAL_BLOQUEADO_RECENCIA','POSJOGO/F360-POS-20261212-RECUP-WORK/RELATORIO_FINAL.md','NAO','34j408cel354sinais254A100E54ABSTER35Elite;5913base;6FT90derivadosRosario;semROIsemhomologacaoTS'])))
wr('INDICE_REGISTROS.csv',idx)
print(json.dumps({k:stats(v) for k,v in scopes.items()},ensure_ascii=False))
print(table([(r['mercado'],r) for r in rank if r['grupo']=='LV4_TOTAL' and r['periodo']=='TODOS' and r['direcao']=='TODOS' and r['mercado']!='TODOS']))
