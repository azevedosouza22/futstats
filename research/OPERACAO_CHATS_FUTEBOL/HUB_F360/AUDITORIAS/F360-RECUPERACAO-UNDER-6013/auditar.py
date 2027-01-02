from pathlib import Path
import json,csv,hashlib,re,collections,math,datetime
import numpy as np
P=Path(__file__).parent;O=P.parent/'f360_over_under_6013';D20=P.parent/'f360_fechamento_20_20261221';BASE=D20/'BASE_EXPERIMENTAL_ATUALIZADA_55COL.csv'
def read(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
def write(fn,rows,fields=None):
 fields=fields or list(dict.fromkeys(k for r in rows for k in r))
 with (P/fn).open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
def js(fn,d):(P/fn).write_text(json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False))
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
base=read(BASE);assert len(base)==6013 and len(base[0])==55 and len({r['id_fonte'] for r in base})==6013;assert sha(BASE)=='93e1832730ce95776057817fe898e5e376415eb9c43871e2159376327e93763b'
by={r['id_fonte']:r for r in base};mets={'Gols':'gols','Finalizações':'finalizacoes','Chutes no gol':'chutes_no_alvo','Escanteios':'escanteios'};pers={'FT':'jogo','1T':'1t','2T':'2t'};seen=set();checks=collections.Counter()
for r in base:
 datetime.date.fromisoformat(r['data']);assert r['data']<='2026-12-20' and r['mandante'] and r['visitante'];key=(r['data'],r['competicao'],r['mandante'].casefold(),r['visitante'].casefold());assert key not in seen;seen.add(key)
 for m in mets.values():
  for p in pers.values():
   h,a,t=[int(r[f'{m}_{k}_{p}']) for k in ['mandante','visitante','total']];assert h>=0 and a>=0 and h+a==t;checks['somasequipes']+=1
  for side in ['mandante','visitante']:
   assert int(r[f'{m}_{side}_jogo'])==int(r[f'{m}_{side}_1t'])+int(r[f'{m}_{side}_2t']);checks['somasperiodos']+=1
 for p in pers.values():
  for s in ['mandante','visitante']:assert int(r[f'chutes_no_alvo_{s}_{p}'])<=int(r[f'finalizacoes_{s}_{p}']);checks['alvo_limite']+=1
oldsha=sha(O/'AUDITORIA_INDIVIDUAL_HISTORICA.csv');frozsha=sha(O/'PREVISOES_RETROSPECTIVAS_CONGELADAS.csv');hist=read(O/'AUDITORIA_INDIVIDUAL_HISTORICA.csv');lookup={(r['id'],r['mercado'],r['periodo']):r for r in hist};assert sum(r['resultado'] in ['ACERTO','ERRO'] for r in hist)==49574
sources=json.loads((P/'fontes/EVIDENCIAS_ORIGINAIS.json').read_text());extra=json.loads((P/'fontes/CODIGOS_DISTINTOS.json').read_text());vers=json.loads((P/'fontes/HISTORICOS_DE_VERSAO.json').read_text());legacy=json.loads((P/'fontes/LEGADOS_E_ESCOPO.json').read_text());inv=[]
def add(tipo,title,path,ver,date,evidence,role,contemporaneo,content=None):
 inv.append(dict(fonte_id=f'F{len(inv)+1:03d}',tipo=tipo,titulo=title,caminho_url=path,versao=ver,data_fonte=date,evidencia=evidence,papel=role,contemporaneidade=contemporaneo,sha256_texto=hashlib.sha256(content.encode()).hexdigest() if content is not None else 'N/D'))
for x in sources['git_docs']:
 c=x['content'];name=x['display_title'];role='GOVERNANCA' if name in ['ESTADO_ATUAL.json','INDICE_REGISTROS.csv','ESTRATEGIAS.json'] else 'EXPERIMENTO_DISTINTO_NAO_LV4'
 ev='approved_strategies vazio;sem promocao' if name=='ESTRATEGIAS.json' else ('v1.2-F:k>=7na direcao;calibracao;p_real-0.03;5mercados-periodos;odds;semElite' if name=='F360_REGRAS_v1.2-F.md' else 'Fonte consultada integralmente;linhagem e escopo separados')
 add('GITHUB',name,x['display_url'],x['sha'],'N/D;versao lida nohead a2e3171',ev,role,'HEAD_POSTERIOR;datas originais registradas separadamente',c)
for x in sources['branch_codes']:
 add('CODIGO_GITHUB',x['display_title'],x['display_url'],x['sha'],'2026-10-25/26;segundo historico do arquivo','ContaUnder;nao escolhe linhaUnderLV4;push emlinha personalizada seimplementado','DESCRITIVO_NAO_SELETOR_LV4','FONTE_ORIGINAL_ANTERIOR20DEZ',x['content'])
for x in extra:
 add('CODIGO_GITHUB',x['display_title'],x['display_url'],x['sha'],'2026-10-29' if 'dailyPattern' in x['display_title'] else '2026-10-28','80%em8–10;4/5;adversario60%;max3sinais;semElite' if 'dailyPatternSignals.ts'==x['display_title'] else 'Testeoufrequenciaindividual;naoequivaleselecaoLV4','PADROES_V1_DISTINTO' if 'dailyPattern' in x['display_title'] else 'DESCRITIVO_INDIVIDUAL','FONTE_ORIGINAL_ANTERIOR20DEZ',x['content'])
for raw in sources['drive_docs']+sources['drive_applications']:
 x=raw['structuredContent'];c=x['content'];name=x.get('title',x.get('display_title',''))
 ev='RegraLV4maiorOver>=70%;EliteOver+buffer;consultaUndernaoalteraescolhaLV4' if 'PROCEDIMENTO' in name else 'LV4Over+Eliteprovisorio;semprotocoloUnder' if '06_RELATORIO' in name else 'Botafogo-BahiaU1.5gols2T@1.95OBSERVAR;F360v1distinto' if '28NOV' in name else 'LinhasLV4Overemabasemodd;F360v1separado'
 add('DRIVE',name,x.get('display_url',x.get('url','')),x.get('id','N/D'),x.get('created_time','N/D'),ev,'PROCEDIMENTO_LV4_OVER' if 'PROCEDIMENTO' in name else 'DOCUMENTO_APLICACAO_DISTINTA' if 'F360v1' in name else 'LV4_OVER','ARQUIVO_ANTERIOR20DEZ;criacao e conteudo separados',c)
for x in sources['studies']:
 c=x['content'];f=x['path'];date=re.search(r'(2026\d{4})',f);d=date[1] if date else 'N/D'
 add('ESTUDO_GITHUB',x['display_title'],x['display_url'],x['sha'],d,'GradeOver/ABSTER;nenhumUnderseletoridentificado noestudo','ESTUDO_LV4_OVER','DATA_EVENTO_NO_NOME;timestamp primeirocommitnaoconferido',c)
for x in sources['prs']['structuredContent']['issues']:
 add('PULL_REQUEST',x['title'],x['display_url'],str(x['issue_number']),x['created_at'],x['body'][:600], 'METODO_OU_INTERFACE_ORIGINAL','PR_ANTERIOR20DEZ' if x['created_at']<'2026-12-20' else 'POSTERIOR',x['body'])
for raw in sources['comments']:
 for x in json.loads(raw['structuredContent']['content']):
  if re.search(r'under|abaixo|LV4|Elite',x.get('body',''),re.I):
   role='INTERPRETACAO_POSTERIOR' if x['created_at']>='2026-12-20' else 'REGISTRO_CONTEMPORANEO'
   add('COMENTARIO',f"Comentario{x['id']}",x['html_url'],str(x['id']),x['created_at'], '\n'.join(l for l in x['body'].split('\n') if re.search('Under|under|LV4|Elite|abaixo',l))[:900],role,role,x['body'])
for group in ['branches']:
 a=[]
 for raw in sources[group]:a+=json.loads(raw['structuredContent']['content'])
 add('CATALOGO_BRANCHES','103branches catalogadas','https://api.github.com/repos/azevedosouza22/futstats/branches','headsa2e3171+102outras','2026-12-22',f'{len(a)}branches;inspecaodirigidadaslinhagensUnder,LV4,Elite;naoalegabuscalinhaporlinhaemtodas','ESCOPO_DE_BUSCA','LEVANTAMENTO_ATUAL')
for title,id in [('AVISO_20261204_PREJOGO_ADENDO_UNDER.md','1LVvQDZQ54VBxgvvE7nW55C4LNzNTSUOa'),('AVISO_20261207_CORRECAO_UNDER.md','1PX5H8Y9CkPWEffbKLTZ0VeKTWisBKijs')]:add('FALSO_POSITIVO_DRIVE',title,'https://drive.google.com/file/d/'+id+'/view',id,'2026-12-04/07','ConteudoH360hoquei;excluido;naofonteF360','EXCLUIDO_OUTRO_PROJETO','NAO_APLICAVEL')
# Preserve first LV4 and current frozen model criterion as primary coding sources.
for label,x,date in [('LV4_INICIAL',vers['initial']['structuredContent'],'2026-10-30T10:42:40Z')]:add('CODIGO_LV4',label,x['display_url'],x['sha'],date,'FuncaoselecionasomenteOver>=70%;zeroUnder','REGRA_LV4_ORIGINAL','CONTEMPORANEO',x['content'])
add('CORE_CONGELADO','radarV4LabToday.ts6ef66d14','https://github.com/azevedosouza22/futstats/blob/6ef66d14a5d814d57dd59e552cf08983bc57d91a/src/radarV4LabToday.ts','b39e8a8a7e90b1016f3d6367a175f9838416f21c','2026-11-06','MaiorOver>=70%;naohaUnder;mesmo criterio auditado anterior','LV4_ORIGINAL','CONTEMPORANEO')
add('ELITE_DOCUMENTAL','Elite04NOV','https://github.com/azevedosouza22/futstats/blob/6ef66d14/research/radar-v4-lab/LV4_ELITE_2026-11-04_TRIAGEM_BRASILEIRAO.json','79d5d8c2764ea154032835f79cbb34af6ce07ea1','2026-11-03T15:48:35Z','10observacoes,>=9Overs,media-linha>=buffer0.8/3/1.5/2;provisorio;nenhumaformulaUnder','ELITE_DOCUMENTAL_OVER','PUBLICADO03NOV;EVENTO04NOV')
write('INVENTARIO_FONTES_METODOLOGICAS.csv',inv)
chron=[
 dict(data_utc='2026-10-21T00:08:07Z',evento='Under em tipos e baselines V2/V3',fonte='5223157feb00c4ab2987ac0a081a0ab3da0f123b/src/radarProspective.ts',escopo='LEGADO_V2V3;NAO_LV4',certeza='Primeiro codigo localizado neste corpus;nao prova primeiraocorrencia absoluta'),
 dict(data_utc='2026-10-26T02:29:35Z',evento='Etapa58contagensOver/Underporperiodo',fonte='24d16dfa392e3c58b14ca6a2b25fb6a6d5417a46',escopo='DESCRITIVO;NAOSELECIONA',certeza='Codigo e historicoGit;25/10BRT'),
 dict(data_utc='2026-10-26',evento='Etapa63linhaescolhidapelousuario e push',fonte='28492c6dccd2d0f1858585019ba843e5a55a84ad/src/radarCustomPeriodLine.ts',escopo='CONSULTA_DESCRITIVA',certeza='VersaoGit ePR63'),
 dict(data_utc='2026-10-28',evento='Frequencias individuais Over/Under',fonte='cff1eee1fb8f03ff1e6db8447be4d8124afcb2ab',escopo='INDIVIDUAL;NAOTOTAL_LV4',certeza='Codigo,PR80/81,issue29'),
 dict(data_utc='2026-10-29T09:31:10Z',evento='Seletor exploratorioDailyPatternSignals',fonte='88b485ab6743393e2dc525be362e20c2d87e0d1d',escopo='PROTOCOLO_DISTINTO:80%,4/5,opp60%;semElite',certeza='Codigo ePR92;naoorigemcomprovadados45'),
 dict(data_utc='2026-10-30T10:42:40Z',evento='MotorLV4isolado',fonte='fcbe94597ef2b41ae0e8e71cdf352ecb6506593a',escopo='MAIOR_OVER>=70%;SEM_UNDER',certeza='Primeira versao e revisao6ef66d14consultadas'),
 dict(data_utc='2026-11-03T15:48:35Z',evento='TriagemEliteprovisoria para04NOV',fonte='cc2f5b4d97d4ed5756c3bca9878319617d8e79f5',escopo='OVER_9/10+MARGEM;SEM_UNDER',certeza='PublicacaoGit03NOVdistinguidadeevento04NOV'),
 dict(data_utc='2026-11-15/18',evento='ProcedimentoDriveoriginalreforcaOver',fonte='1lSrZ07mbxw4H0yBYRHnIJAkE4nAGubXi;1AFOc6EKqiCe5_GUhMmjdiuyEQETrMTwt',escopo='NAOTROCAR_OVER_POR_UNDER',certeza='MetadadosDrive e conteudo integral'),
 dict(data_utc='2026-11-28T22:48:31Z',evento='AplicacaoUnderF360v1Botafogo-Bahia',fonte='1qxLFDe90CujcPaoMDW6t5uKXsm-Nqp-u',escopo='U1.5gols2T@1.95OBSERVAR;NAOAPOSTAREAL',certeza='CriacaoDrive28NOV;codigov1publicado01DEZ'),
 dict(data_utc='2026-12-01T00:20:13Z',evento='PublicacaoGitIND-F360-v1',fonte='ad9a494acb1b47ad818ce7f4560660b0bfdee1e2',escopo='SHRINKAGE_K20_ODDS;SEM_LV4_ELITE',certeza='TimestampGitposterioraaplicacoes28/29NOV'),
 dict(data_utc='2026-12-01T00:56:51Z',evento='F360v1.2-Fcalibrado',fonte='7a25baad6140e0af356d0a76ce337b443b122f6d',escopo='5mercadosperiodos;golsFT/alvo/finalizacoesfora;semElite',certeza='Codigo/regras originais;naoequivaleaochat20'),
 dict(data_utc='2026-12-20T02:00:45Z',evento='45Under nos estudos denominadosLV4/Elite',fonte='MATRIZES_ORIGINAIS_RECUPERADAS_20DEZ.csv;extratoschat',escopo='35A10E,13jogos;primeiroUnderElite localizadonesseconjuntodefontes',certeza='Timestamp referido;semexportacaonativa;seletor/baseoriginalND'),
 dict(data_utc='2026-12-21/22',evento='Auditoria6013 e recuperacaometodologica',fonte='a2e3171;presenteauditoria',escopo='POSTERIOR;NAOPROVAORIGEMDOPROTOCOLO',certeza='Interpretacoes posteriores segregadas')]
write('CRONOLOGIA_METODOLOGICA.csv',chron)
# Forty-five fixed documentary lines: only reconcile supplied lines, never select new ones.
orig=read(D20/'MATRIZES_ORIGINAIS_RECUPERADAS_20DEZ.csv');audit=read(D20/'AUDITORIA_INDIVIDUAL_SINAIS_20DEZ.csv');actualby={r['decisao_id']:r for r in audit};under=[r for r in orig if r['direcao']=='Under'];assert len(under)==45
rows=[];windows=[]
SET={('Escanteios','FT'):[7.5,8.5,9.5,10.5,11.5],('Escanteios','1T'):[2.5,3.5,4.5,5.5],('Escanteios','2T'):[3.5,4.5,5.5,6.5],('Gols','1T'):[.5,1.5],('Gols','2T'):[.5,1.5,2.5]}
for x in under:
 r=x.copy();h=lookup[(x['id_flashscore'],x['mercado'],x['periodo'])];ids=h['historicos'].split(';');vs=[];L=float(x['linha']);m=mets[x['mercado']];p=pers[x['periodo']]
 for id in ids:
  b=by[id];assert b['data']<'2026-12-20';v=int(b[f'{m}_total_{p}']);vs.append(v);windows.append(dict(decisao_id=x['decisao_id'],historico_id=id,data=b['data'],competicao=b['competicao'],mandante=b['mandante'],visitante=b['visitante'],mercado=x['mercado'],periodo=x['periodo'],total=v,linha_fornecida=L,abaixo=v<L,proveniencia='RECONSTRUCAO_SNAPSHOT6013;NAOIDORIGINALRECUPERADO'))
 total=int(by[x['id_flashscore']][f'{m}_total_{p}']);res='ACERTO' if total<L else 'ERRO' if total>L else 'VOID';assert res==actualby[x['decisao_id']]['resultado']
 hits=sum(v<L for v in vs);mean=sum(vs)/len(vs);sd=float(np.std(vs,ddof=1));r.update(resultado_observado=total,resultado=res,frequencia_recalculada=f'{hits}/{len(vs)}',frequencia_numerica_confere=hits==int(x['frequencia']) and len(vs)==10,media_reconstruida=mean,volatilidade_reconstruida=sd,margem_linha_menos_media=L-mean,distancia_real_linha=total-L,defasagem_dias=(datetime.date(2026,12,20)-max(datetime.date.fromisoformat(by[id]['data']) for id in ids)).days,historicos_ids_reconstruidos=';'.join(ids),historicos_ids_originais='N/D_NAO_RECUPERADOS',regra_justificou_selecao='N/D_SELETOR_ORIGINAL_LV4_UNDER_NAO_RECUPERADO',classificacao_reproducao='REGRA_INDISPONIVEL',reproducao_componentes='CONTAGEM E RESULTADO CONFERIDOS;NAO SELETOR',classificacao_Elite_original=x['metodo'],criterio_Elite_Under_formal='N/D;STAR_RECUPERADA_NAO_EQUIVALE_CRITERIO_FORMAL',compativel_grade_v12f_distinta=L in SET.get((x['mercado'],x['periodo']),[]),compatibilidade_v12f_nao_prova_origem=True,linha_oferecida_casa='NAO_COMPROVADA',aposta_executada='NAO_COMPROVADA')
 rows.append(r)
assert sum(r['resultado']=='ACERTO' for r in rows)==35 and sum(r['resultado']=='ERRO' for r in rows)==10
write('RECONCILIACAO_45_SINAIS_UNDER_20DEZ.csv',rows);write('HISTORICOS_RECONSTRUIDOS_45.csv',windows)
# Record blockers as metadata, not fabricated historical picks.
write('SINAIS_UNDER_REPRODUZIDOS.csv',[dict(tipo_registro='INDISPONIBILIDADE;NAO_SINAL',status='BLOQUEADO_SEM_PROTOCOLO_ORIGINAL_LV4_UNDER',quantidade_sinais_reproduzidos=0,partidas_historicas_elegiveis='N/D_REGRA_AUSENTE',acertos='N/D',erros='N/D',taxa='N/D',observacao='45 linhas fornecidas conciliadas documentalmente;nao geram algoritmohistorico')])
leagues=sorted({r['liga'] for r in read(O/'CATALOGO_PARTIDAS.csv')});blocked=[]
for lg in leagues:blocked.append(dict(liga=lg,populacao='HISTORICO_UNDER',status='N/D_PROTOCOLO_AUSENTE',partidas_elegiveis='N/D',sinais_reproduzidos=0,acertos='N/D',erros='N/D',ABSTER='N/D',ND='REGRA_SELETOR_AUSENTE',VOID='N/D',taxa_acerto='N/D',taxa_erro='N/D',ic95_inf='N/D',ic95_sup='N/D',ic95_partida_inf='N/D',ic95_partida_sup='N/D'))
write('RANKING_UNDER_POR_LIGA.csv',blocked)
write('RANKING_UNDER_MERCADO_PERIODO.csv',[dict(mercado=m,periodo=p,status='N/D_PROTOCOLO_AUSENTE',sinais_reproduzidos=0,partidas_elegiveis='N/D',taxa_acerto='N/D',ic95='N/D') for m in mets for p in pers])
write('RANKING_UNDER_LINHA_FREQUENCIA.csv',[dict(mercado=m,periodo=p,linha=L,frequencia=f,metodo=method,populacao='HISTORICO_BLOQUEADO;LINHA_APENAS_DOCUMENTAL',sinais_reproduzidos=0,partidas_elegiveis='N/D',taxa_acerto='N/D',ic95='N/D') for m,p,L,f,method in sorted({(r['mercado'],r['periodo'],r['linha'],r['frequencia'],r['metodo']) for r in rows})])
write('VALIDACAO_TEMPORAL_UNDER.csv',[dict(bloco=b,data_inicial=lo,data_final=hi,status='N/D_REPRODUCAO_UNDER_BLOQUEADA',partidas_elegiveis_under='N/D',sinais_reproduzidos_under=0,observacao='CortesOverpreservadosapenasreferencia;naoassumirelegibilidade4822paraUnder') for b,lo,hi in [('DESENVOLVIMENTO','inicio','2026-04-25'),('VALIDACAO','2026-04-26','2026-09-12'),('TESTE_FINAL','2026-09-13','2026-12-20')]])
# Reuse frozen inferential results without running a new Under model or moving the goalposts.
rob=read(O/'ANALISE_ROBUSTEZ_IC95.csv');write('ROBUSTEZ_E_IC95.csv',[dict(r,origem='AUDITORIA_OVER_UNDER6013_CONGELADA;NAONOVOREPLAYUNDER') for r in rob])
rawranks=read(O/'RANKINGS_COMPLETOS.csv');over=[r for r in rawranks if r['coorte']=='RETROSPECTIVO_TOTAL' and r['dimensao']=='METODO' and r['lado']=='Over'];comp=[]
for method in ['LV4_CONVENCIONAL','ELITE']:
 r=next(r for r in over if r['metodo']==method);comp.append(dict(grupo='Over '+method,populacao='HISTORICO_REFERENCIA_CONGELADA',partidas=r['partidas'],sinais=r['sinais'],acertos=r['acertos'],erros=r['erros'],taxa=r['taxa_acerto'],ic95_inf=r['ic95_inf'],ic95_sup=r['ic95_sup']))
for method in ['LV4_CONVENCIONAL','ELITE']:comp.append(dict(grupo='Under '+method,populacao='HISTORICO_BLOQUEADO',partidas='N/D',sinais=0,acertos='N/D',erros='N/D',taxa=None,ic95_inf=None,ic95_sup=None))
write('COMPARATIVO_CONGELADO.csv',comp)
def wilson(a,n):
 z=1.959963984540054;p=a/n;de=1+z*z/n;ce=(p+z*z/(2*n))/de;er=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/de;return[max(0,ce-er),min(1,ce+er)]
by_met=collections.defaultdict(list)
for r in rows:by_met[r['metodo']].append(r)
summary=dict(classificacao_aceitacao='C. PROTOCOLO ORIGINAL NÃO RECUPERADO — REPRODUÇÃO BLOQUEADA',escopo_decisao='SeletorUnderLV4/Elitequejustificariaos45sinais20/12;naonegaoutrosprotocolosUnder',fontes_inventariadas=len(inv),branches_catalogadas=103,estudos_hub_lidos=23,comentarios_lidos=135,PRs_relevantes=18,base_preservada=6013,base_sha256=sha(BASE),over_auditoria_sha256=oldsha,over_congelamento_sha256=frozsha,regras_under_lv4_suficientes=False,linhas_documentais_conciliadas=45,contagens_conferidas=sum(r['frequencia_numerica_confere'] for r in rows),reproducoes_exatas_seletor=0,partidas_elegiveis_under=None,sinais_historicos_under_reproduzidos=0,documental=dict(partidas=len({r['id_flashscore'] for r in rows}),datas=1,acertos=35,erros=10,taxa=35/45,ic95=wilson(35,45),por_metodo={k:dict(acertos=sum(r['resultado']=='ACERTO' for r in v),erros=sum(r['resultado']=='ERRO' for r in v),sinais=len(v)) for k,v in by_met.items()}),grade_v12f_numericamente_compativeis=sum(r['compativel_grade_v12f_distinta'] for r in rows),models_changed=False,recencia_bloqueada=True,checks=dict(checks),limits=['Versao/baseoriginaleIDsoriginais45ND','Contagemcorretanaoprovaescolhadalinha','ProtocolosRadarPatterns/F360v1/v12distintosnaoatribuiveisa45','UnderhistoricoelegibilidadeND;nao0%acerto','Semnegociabilidade/odds/apostasUnder20comprovadas'])
js('RESULTADOS.json',summary)
for cp,st in [('CP01','INVENTARIO_CONCLUIDO'),('CP02','CRONOLOGIA_E_LINHAGENS_DISTINTAS_RECUPERADAS;SELETOR_LV4_UNDER_ND'),('CP03','45_DOCUMENTAIS_CONCILIADOS;SELECAO_ORIGINAL_ND'),('CP04','BRIGHTON_CINCO_UNDER_AUDITADOS'),('CP05','DECISAO_FORMAL_C_BLOQUEADO'),('CP06','NAO_EXECUTADO_SEM_PROTOCOLO;NAOCRIARMODELO'),('CP07','BLOQUEADO;ZEROSINAISNAOE0%ACERTO'),('CP08','REFERENCIA_OVER_PRESERVADA;UNDER_HIST_ND'),('CP09','CORTESTEMPORAIS_E_ROBUSTEZ_REFERENCIADOS;SEM_REPLAY_UNDER')]:js('CHECKPOINT_'+cp+'.json',dict(status=st,decisao=summary['classificacao_aceitacao'],modelos_alterados=False,base_sha256=sha(BASE)))
js('workbook_data.json',dict(resumo=summary,under45=rows,historicos45=windows,brighton=[r for r in rows if r['id_flashscore']=='ERRNfIoB'],bloqueios=blocked,comparacao=comp,cronologia=chron,inventario=inv,robustez=rob))
assert oldsha==sha(O/'AUDITORIA_INDIVIDUAL_HISTORICA.csv') and frozsha==sha(O/'PREVISOES_RETROSPECTIVAS_CONGELADAS.csv')
print(json.dumps(summary,ensure_ascii=False,indent=2))
