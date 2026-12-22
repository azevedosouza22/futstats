from pathlib import Path
import json,csv,hashlib,html,collections,math
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.pagesizes import A4,landscape
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
P=Path(__file__).parent;D=json.loads((P/'workbook_data.json').read_text());S=D['resumo'];U=D['under45'];B=D['brighton'];O=P.parent/'f360_over_under_6013'
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def pct(v):
 try:return f'{float(v)*100:.2f}%'.replace('.',',')
 except:return 'N/D'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
S['escopo_decisao']='Seletor Under LV4/Elite que justificaria os 45 sinais de 20/12; não nega outros protocolos Under.'
S['limits']=['Versão, hash da base e IDs históricos originais dos 45 sinais não recuperados.','Contagens compatíveis não comprovam a escolha da linha.','Radar, DailyPatternSignals, F360v1 e v1.2-F têm escopos diferentes; não atribuíveis automaticamente aos 45 sinais.','Elegibilidade histórica Under N/D; ausência de reprodução não equivale a 0% de acerto.','Sem comprovação de linhas negociáveis, odds ou apostas Under de 20/12.']
(P/'RESULTADOS.json').write_text(json.dumps(S,ensure_ascii=False,indent=2));D['resumo']=S;(P/'workbook_data.json').write_text(json.dumps(D,ensure_ascii=False))
protocol='''# Recuperação do protocolo Under — F360 / 6.013 partidas

**Decisão C: PROTOCOLO ORIGINAL NÃO RECUPERADO — REPRODUÇÃO BLOQUEADA.**

O escopo desta decisão é o seletor **Under LV4/Elite responsável pelos 45 sinais documentais de 20/12/2026**. Foram recuperadas rotinas Under legítimas de outras linhagens. Elas não constituem evidência suficiente de origem desses 45 sinais e não foram utilizadas como substitutas.

## Fontes e linhagens comprovadas

| Linhagem | Fonte original / versão | Regra comprovada | Limite de atribuição |
|---|---|---|---|
| Legado Radar V2/V3 | radarProspective.ts, commit 5223157, 21/10 00:08 UTC | Tipos, baselines e avaliação Over/Under | Não é LV4/Elite |
| Etapa 58 | radarPeriodLineComparison.ts, commit 24d16df, 26/10 02:29 UTC | Contagem em grade ilustrativa, mínimo 5 observações; Under complementar ao Over em meias linhas | Fonte declara caráter descritivo, sem previsão/seleção |
| Etapa 63 | radarCustomPeriodLine.ts, branch 28492c6 | Linha informada pelo usuário; >, < e igualdade/push; 0–500 em passos de 0,5 | Não escolhe a linha |
| DailyPatternSignals / PR92 | dailyPatternSignals.ts, 88b485a, 29/10 | Janela por mando, 8–10 jogos e >=80%; recentes 4/5; adversário >=60% com >=5; limites de sinais/calendário | Experimento diferente, sem Elite; PR DRAFT não incorporada |
| LV4 original | radarV4LabToday.ts, fcbe945 em 30/10; referência 6ef66d14 | Últimos 5 de cada equipe, mesma liga/temporada, deduplicação; >=8 IDs/observações; maior linha Over com >=70% | Não possui seletor Under |
| Elite documental provisório | LV4_ELITE_2026-11-04_TRIAGEM_BRASILEIRAO.json, cc2f5b4 | 10 observações, >=9 Over; margem média−linha 0,8 gols / 3 finalizações / 1,5 alvo / 2 escanteios | Triagem provisória Over, não função Elite Under homologada |
| Procedimentos Drive | 04_PROCEDIMENTO_CONSULTA_LV4_ELITE.md (15/11) e REFERENCIA_PROCEDIMENTO_LV4_ORIGINAL.md (18/11) | Consulta Under personalizada é descritiva; descartar/abster não implica trocar Over por Under | Não formaliza seletor Under LV4/Elite |
| F360v1 com odds | Aplicação F360v1_28NOV2026.xlsx; código f360v1.py publicado ad9a494 em 01/12 | Linhas da casa, 5+5 deduplicados, de-vig, shrinkage K=20, EV/edge/odds; critérios próprios | Experimento com odds, sem Elite; código Git posterior à aplicação |
| F360v1.2-F | Regras e v12f.py, 7a25baa em 01/12 | k>=7/10, calibração, margem -0,03, odds mínima, odds 1,4–2; até 2 seleções distintas por jogo | Só escanteios FT/1T/2T e gols 1T/2T; exclui gols FT, finalizações e alvo; sem Elite |
| Documental 20/12 | Extratos de conversa normalizados; timestamp referido 20/12 02:00:45 UTC | 45 linhas Under, frequência publicada e estrelas/classificação | Exportação nativa, histórico exato e algoritmo de escolha não recuperados |

## Critérios ainda não comprovados para o seletor-alvo

Não foram recuperados critérios determinísticos de escolha da linha Under, margens por mercado/período, desempate Over/Under, grade completa permitida, condições de Elite Under, abstenção específica ou versão do código que produziria os 45 sinais. A legenda de frequência/estrela não resolve a seleção entre várias linhas possíveis. Não é admissível inverter o operador do LV4 Over para preencher essas lacunas.

A janela candidata 5+5, sem mando, foi usada apenas para conferir contagens das linhas já publicadas: 32/45 coincidem e 13 divergem. Os IDs reconstruídos e as médias/desvios estão marcados como reconstruídos; não são os históricos originais comprovados. Nenhuma linha foi gerada por esse procedimento.

A existência de protocolo Under em outro motor não prova sua incorporação formal no LV4/Elite. 18/45 linhas são numericamente compatíveis com a grade v1.2-F, o que também não demonstra sua origem.

## Decisão de reprodução

0/45 reproduções exatas do **seletor**, 45 classificados REGRA_INDISPONIVEL. Os resultados observados continuam 35 acertos e 10 erros, em 13 partidas de uma única data. Elegibilidade Under histórica N/D; 0 sinais históricos gerados; taxas e intervalos históricos Under N/D. Não foi criada implementação substituta, nem aplicados parâmetros inferidos aos 6.013 jogos.

As fontes integrais, versões, hashes e evidências constam no inventário e no pacote de evidências. Todas as datas são de publicação/versionamento quando conhecidas; não comprovam disponibilidade pré-jogo das estatísticas em cada simulação.
'''
(P/'PROTOCOLO_UNDER_ORIGINAL_RECUPERADO.md').write_text(protocol)
limits='''# Limitações e pendências

- Classificação C refere-se ao seletor Under LV4/Elite dos 45 sinais de 20/12; outros protocolos Under foram encontrados e segregados.
- Foram catalogadas 103 branches, lidos 23 estudos do HUB, 18 PRs pertinentes e 135 comentários; o inventário possui 129 registros de evidência. A pesquisa não equivale a leitura de todos os arquivos de todas as branches, de conversas não acessíveis ou de arquivos excluídos.
- Primeira ocorrência significa primeira localizada no corpus examinado, não prova de primeira ocorrência absoluta no projeto.
- Não há exportação nativa integral do chat de 20/12. Timestamp referido não equivale a carimbo independente imutável. A normalização recuperada foi preservada.
- Base e parâmetros originais dos 45 sinais não possuem versão/hash comprovados. A base 6.013 contém partidas posteriores às janelas; foi imposta seleção estrita de datas anteriores. A disponibilidade real dos dados naquela data continua não comprovada.
- Das 45 frequências, 32 coincidem e 13 divergem sob a janela candidata; isso não autoriza corrigir frequências publicadas nem concluir qual regra realmente foi usada.
- 24 sinais possuem estrela Elite e 21 convencional no registro recuperado; não foi recuperada regra determinística Elite Under.
- Elegibilidade Under histórica N/D. Zero sinais gerados é um estado do processo, não taxa de acerto de zero nem 6.013 abstenções.
- Os 45 sinais documentais são 35 acertos/10 erros, 13 partidas de uma data: não constituem teste temporal independente ou 45 observações independentes.
- A auditoria Over e seus nove contrastes/intervalos são referências congeladas. Nenhum novo teste histórico Under foi executado. Não há contraste histórico comparável Over×Under disponível.
- Bootstrap anterior: 10.000 tentativas, semente 20261222; réplicas válidas por contraste explicitadas; dependência por partida; correção BH em 9 contrastes. Todos q>0,05. Intervalos de Wilson supõem observações Bernoulli independentes e são apenas descritivos quando há sinais do mesmo jogo.
- Linhas teóricas não comprovam negociação ou odds. Não há comprovantes Under executados que permitam ROI nesta missão.
- Falsos positivos de avisos Under H360 foram excluídos por pertencerem ao hóquei. Nenhuma regra foi transferida entre projetos.
- Nenhuma edição na base, modelos, parâmetros, previsões anteriores, Radar, Android, produção ou jogos pessoais. Sem merge/deploy; bloqueio de recência mantido.

## Condição para retomar

Obter o registro contemporâneo completo do seletor: versão, regra de escolha/desempate, grade, Elite, abstenções, histórico/IDs e exemplos. Só depois congelar código isolado e testes de paridade antes de qualquer avaliação histórica. Múltiplas versões legítimas deverão permanecer separadas.
'''
(P/'LIMITACOES_E_PENDENCIAS.md').write_text(limits)
learn='''# Aprendizagem documental e estatística — Under F360

A pesquisa distingue capacidade de calcular frequência Under, seleção automática em motor experimental e incorporação formal ao LV4/Elite. Elas são etapas diferentes: uma consulta correta não identifica por que uma linha foi escolhida.

O legado V2/V3, a comparação descritiva de períodos, DailyPatternSignals e F360v1/v1.2-F demonstram uso Under no projeto antes de 20/12. Não demonstram continuidade metodológica para os 45 sinais LV4/Elite dessa data. A primeira aplicação localizada com linha e odds foi Botafogo×Bahia, 28/11, gols 2T Under 1,5 @1,95, status OBSERVAR; não aposta executada. O código correspondente foi publicado no Git depois. A primeira aplicação Under rotulada LV4/Elite localizada neste corpus é a de 20/12; primeira Elite Under anterior permanece não determinada.

A reconciliação preserva 35/45 acertos (77,78%; Wilson 63,73–87,46%), sem promoção estatística. Convencional 17/21 e Elite 18/24 não demonstram vantagem de um método sobre outro: composições diferentes, 13 partidas, um dia e regra ausente.

A janela candidata reproduz 32 frequências e diverge em 13. As divergências concentram-se em Schalke, Celta, Getafe e Torino e exigem recuperar snapshot/base/IDs originais, não ajustar parâmetros. Todos os cinco Under de Brighton têm contagens candidatas compatíveis, mas nenhum possui seletor original demonstrado. Coincidência de contagem não valida metodologia.

Brighton: Under 3,5 gols FT, 2,5 gols 2T, 10,5 alvo FT, 6,5 alvo 2T e 11,5 escanteios FT erraram. Margens de erro: 0,5; 0,5; 2,5; 1,5; 1,5 unidades. Há só um episódio; não é fundamento para eliminar Under. Em toda a amostra documental, 3/10 erros excedem média reconstruída+2 desvios; resultados extremos não explicam todos os erros. O diagnóstico é posterior e não causal.

A comparação documental anterior Over−Under é +16,55 pontos percentuais, mas IC por partida -2,29 a +40,26 pp; não confirma superioridade. Excluindo Brighton, a diferença cai para +6,57 pp, IC -4,97 a +18,80 pp. São sensibilidades já publicadas, não novos filtros; nenhum dos nove contrastes anteriores passou BH a 5%.

Hipóteses futuras: (1) divergência de snapshot versus regra de janela; (2) seleção Under em chat possivelmente distinta da função LV4; (3) efeitos de composição de linha/mercado; (4) caudas e dependência de sinais. Todas permanecem hipóteses. Não foram ajustados modelos, nem aplicadas regras inferidas. A prioridade é documentação contemporânea e validação prospectiva congelada após recuperação suficiente.
'''
(P/'RELATORIO_APRENDIZAGEM.md').write_text(learn)
reg={'mission':'F360-RECUPERACAO-UNDER-6013','date_brt':'2026-12-22','reference_commit':'a2e3171c0f16b8813c9b0ce0257d16d9bfcbef37','acceptance':S['classificacao_aceitacao'],'scope':S['escopo_decisao'],'base':{'rows':6013,'columns':55,'sha256':S['base_sha256'],'drive_id':'1KUY6SyIWTkZxkyvrcLd1-rbyGC9rMLzO','mutated':False},'frozen_over':{'signals':49574,'hits':35027,'errors':14547,'eligible':4822,'sha_audit':S['over_auditoria_sha256'],'sha_frozen':S['over_congelamento_sha256'],'mutated':False},'documental':S['documental'],'selection_reproductions_exact':0,'counts_matching_candidate_window':32,'counts_diverging':13,'under_historical_eligibility':None,'under_historical_signals_generated':0,'under_historical_rate':None,'candidate_window':'Only descriptive verification: last5/team, union IDs, same league-season, strictly earlier date; snapshot6013 not original proof','not_performed':['newUnderSelector','walkforwardUnder','newUnderTemporalTests','newUnderBootstrap','parameterOptimization'],'reused_statistics':{'bootstrap_attempts':10000,'seed':20261222,'unit':'match','BH_family':9,'note':'Previously published contrasts; no new Under historical result'},'libraries':{'python':'numpy, reportlab, matplotlib, PyMuPDF; read-only openpyxl verification','xlsx':'@oai/artifact-tool JS'},'protected':['base6013','LV4','Elite','Radar','Android','production','personal659','originalPredictions'],'recency_lock':True,'merge':False,'deploy':False}
(P/'REGISTRO_REPRODUTIBILIDADE.json').write_text(json.dumps(reg,ensure_ascii=False,indent=2))
pdfmetrics.registerFont(TTFont('DV','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'));pdfmetrics.registerFont(TTFont('DVB','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'));sty=getSampleStyleSheet()
for n,size,leading,font in [('Body',9,13,'DV'),('Head',18,23,'DVB'),('Sub',11,15,'DVB'),('Cell',7.5,10,'DV')]:sty.add(ParagraphStyle(name='F'+n,fontName=font,fontSize=size,leading=leading,spaceAfter=7))
def pa(s):return Paragraph(html.escape(str(s)),sty['FBody'])
def tb(h,rows,w):
 t=Table([[Paragraph(html.escape(str(x)),sty['FCell']) for x in r] for r in [h]+rows],colWidths=w,repeatRows=1);t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e7edf2')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f4f6f8')]),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]));return t
def pdf(fn,title,items):
 def foot(c,d):c.setFont('DV',7);c.drawString(30,20,'F360 | Pesquisa documental | 22/12/2026 BRT | Modelos preservados');c.drawRightString(805,20,str(d.page))
 SimpleDocTemplate(str(P/fn),pagesize=landscape(A4),leftMargin=30,rightMargin=30,topMargin=28,bottomMargin=35).build([Paragraph(title,sty['FHead'])]+items,onFirstPage=foot,onLaterPages=foot)
answer=[('1. Protocolo encontrado?','Não para o seletor Under LV4/Elite dos 45 sinais. Outros protocolos Under foram recuperados e segregados.'),('2. Origem e versão','Legados Radar em outubro; DailyPatternSignals em 29/10; F360v1 em 28/11 e v1.2-F em dezembro. Atribuição dos 45 ao seletor original N/D.'),('3. Regras comprovadas','Frequências descritivas e regras dos motores distintos documentadas. Escolha de linha, desempate e Elite Under-alvo não recuperados.'),('4. Reprodução dos 45','0 seletores reproduzidos exatamente. 45 registros conciliados; 32 contagens candidatas coincidem e 13 divergem. Resultados: 35 acertos / 10 erros.'),('5–7. Histórico Under','Elegibilidade N/D; 0 sinais gerados; taxa e IC95% históricos N/D. Não equivale a zero acertos ou 6.013 abstenções.'),('8. Over versus Under','Comparação histórica em condições comuns indisponível. Diferença documental anterior não confirmou superioridade com IC por partida.'),('9–11. Ligas, erros e estabilidade','Nenhum ranking histórico Under ou estabilidade temporal pode ser homologado. Documental: 13 partidas de uma data; Brighton concentra 5/10 erros.'),('12–13. Limitações e futuro','Recuperar exportação contemporânea, snapshot, IDs históricos e algoritmo completo. Não inferir regras para obter coincidência.')]
items=[pa(S['classificacao_aceitacao']),pa(S['escopo_decisao']),tb(['Pergunta','Resposta'],answer,[170,610]),PageBreak(),Paragraph('Evidências e comparação congelada',sty['FSub']),pa('129 evidências inventariadas; 103 branches catalogadas; 23 estudos lidos; 18 PRs pertinentes e 135 comentários. A busca não cobre conversas inacessíveis nem cada arquivo de todas as branches.'),tb(['Grupo / população','Sinais','Acertos','Erros','Taxa','Wilson 95%'],[[r['grupo'],r['sinais'],r['acertos'],r['erros'],pct(r['taxa']),pct(r['ic95_inf'])+' – '+pct(r['ic95_sup'])] for r in D['comparacao']],[240,70,70,70,90,240]),pa('Elite não é contabilizado novamente no convencional. As taxas Over são referências históricas congeladas, não resultado de uma nova execução. Under documental: 35/45 = 77,78%; Wilson 63,73–87,46%. Convencional 17/21; Elite 18/24; os grupos não são amostras comparáveis.'),pa('Base original: 6.013 partidas, 55 colunas, IDs únicos, integridade e consistência conferidas. SHA-256: '+S['base_sha256']),pa('Nenhuma alteração em LV4, Elite, parâmetros, previsões, base, Radar, Android, produção ou registros pessoais. Bloqueio de recência mantido. Sem merge ou deploy.')]
pdf('RELATORIO_EXECUTIVO_UNDER.pdf','F360 Under — recuperação metodológica e decisão de viabilidade',items)
pdf('CRONOLOGIA_EVOLUCAO_UNDER.pdf','Cronologia Under — linhagens e limites de atribuição',[pa('Datas de commit/publicação não são prova de disponibilidade pré-jogo dos dados. Primeira ocorrência significa primeira localizada neste corpus, não origem absoluta.'),tb(['UTC','Evento','Fonte / versão','Escopo e certeza'],[[r['data_utc'],r['evento'],r['fonte'],r['escopo']+'; '+r['certeza']] for r in D['cronologia']],[115,185,230,250]),pa('Os procedimentos Drive de 15 e 18/11 distinguem consulta Under e escolha LV4 Over. A primeira aplicação Under LV4/Elite localizada no corpus é 20/12, a partir de extratos recuperados; uma origem anterior não pôde ser demonstrada. Não há versão comprovada do seletor correspondente.')])
mis=[r for r in U if not r['frequencia_numerica_confere']]
# CSV booleans in workbook data are real bool.
assert len(mis)==13
pdf('DIAGNOSTICO_ERROS_UNDER.pdf','Diagnóstico Under — erros e divergências documentais',[pa('45 sinais, 13 partidas, uma data; 35 acertos e 10 erros. Não representa auditoria Under histórica. Médias e desvios abaixo são reconstruídos, não médias originais recuperadas.'),tb(['Brighton: mercado','Período','Under','Real','Margem de erro','Freq. publicada / candidata','Média reconstruída'],[[r['mercado'],r['periodo'],r['linha'],r['resultado_observado'],r['distancia_real_linha'],str(r['frequencia'])+'/10 / '+r['frequencia_recalculada'],round(r['media_reconstruida'],2)] for r in B],[135,60,60,60,100,175,190]),pa('Cinco Under errados; seis Over corretos e um ABSTER. As cinco contagens candidatas coincidem, mas nenhuma comprova a escolha da linha. Eventos excepcionais não demonstram causalidade. Apenas 3/10 erros Under documentais excedem média reconstruída+2 desvios; 3 superam o máximo histórico de 10 jogos.'),PageBreak(),Paragraph('13 divergências de frequência',sty['FSub']),tb(['Partida','Mercado','Período','Linha','Publicada','Candidata'],[[r['mandante']+' × '+r['visitante'],r['mercado'],r['periodo'],r['linha'],str(r['frequencia'])+'/10',r['frequencia_recalculada']] for r in mis],[245,150,60,75,100,150]),pa('As frequências publicadas foram preservadas. Diferenças podem decorrer de snapshot, janela, mando, transcrição ou outra regra, sem evidência para distinguir. Não houve correção retrospectiva nem adaptação de modelo.'),pa('Disponibilidade de linha de casa, odds e apostas Under executadas não comprovada; ROI não calculado. A fonte nativa do chat, IDs originais e snapshot permanecem necessários.')])
# Descriptive heat map: source reference Over; target Under unavailable. Documental panel separate.
maps=read(O/'MAPA_POR_LIGA.csv');print('mapkeys',maps[0].keys())
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9})
with PdfPages(P/'MAPAS_DE_CALOR_OVER_UNDER.pdf') as out:
 fig,ax=plt.subplots(figsize=(12,8));ax.axis('off');ax.set_title('Histórico Under por liga × mercado × período: N/D',fontsize=17,pad=20)
 leagues=[r['liga'] for r in D['bloqueios']];labels=['Gols FT','Gols 1T','Gols 2T','Final. FT','Final. 1T','Final. 2T','Alvo FT','Alvo 1T','Alvo 2T','Cant. FT','Cant. 1T','Cant. 2T'];t=ax.table(cellText=[['N/D']*12 for _ in leagues],rowLabels=leagues,colLabels=labels,loc='center',cellLoc='center');t.auto_set_font_size(False);t.set_fontsize(7);t.scale(.78,1.75)
 for (r,c),cell in t.get_celld().items():cell.set_facecolor('#e2e5e8' if r else '#cbd5df')
 fig.text(.03,.05,'Cinza = seletor original não recuperado. Elegibilidade, n e IC Under N/D.\n0 sinais históricos gerados; não é 0% de acerto. Tabelas complementares publicadas em CSV/XLSX.',fontsize=10);out.savefig(fig,bbox_inches='tight');plt.close(fig)
 fig,ax=plt.subplots(figsize=(12,5));groups=[('Over documental 20/12',133,8),('Under documental 20/12',35,10)]
 for i,(name,a,e) in enumerate(groups):
  n=a+e;p=a/n;z=1.95996398454;den=1+z*z/n;c=(p+z*z/(2*n))/den;hw=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den;ax.barh(i,p*100,color='#238b45');ax.barh(i,(1-p)*100,left=p*100,color='#cb3335');ax.errorbar(p*100,i,xerr=[[max(0,(p-c+hw)*100)],[max(0,(c+hw-p)*100)]],fmt='o',color='black',capsize=5);ax.text(101,i,f'{p:.2%} | n={n} | IC {c-hw:.2%}–{c+hw:.2%}',va='center')
 ax.set_yticks(range(2),[x[0] for x in groups]);ax.invert_yaxis();ax.axvline(50,color='#596673',ls='--');ax.set_xlim(0,145);ax.set_xlabel('Percentual de sinais; Wilson descritivo, dependência por partida');ax.set_title('População documental separada — uma data, amostra pequena');fig.text(.02,.01,'Verde: acertos; vermelho: erros. Sem inferência de superioridade e sem rentabilidade.',fontsize=9);fig.tight_layout(rect=(0,.05,1,1));out.savefig(fig);plt.close(fig)
# Checkpoints are process evidence, not homologation.
for n,detail in [(10,'Relatórios e registros explícitos de indisponibilidade produzidos; publicação pendente de verificação.'),(11,'Verificação local; publicação e commit terão registro próprio com IDs e hashes.')]:
 (P/f'CHECKPOINT_CP{n:02}.json').write_text(json.dumps({'checkpoint':f'CP{n:02}','date_brt':'2026-12-22','status':'CONCLUIDO_LOCAL_PUBLICACAO_PENDENTE','decision':'C','detail':detail,'models_changed':False},ensure_ascii=False,indent=2))
print('reports generated; 13 divergences, 32 counts match')
