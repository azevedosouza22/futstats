from pathlib import Path
import json,csv,html,collections,math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,Image,PageBreak
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.pagesizes import A4,landscape
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
P=Path(__file__).parent;D=json.loads((P/'workbook_data.json').read_text());S=D['summary'];R=D['rankings'];A=D['audit']
H=Path('/workspace/scratch/41b66faaf8c7/outputs/f360_historica_20261218')
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def pct(x):return 'N/D' if x is None else f'{float(x)*100:.2f}%'.replace('.',',')
def ic(r):return f"{pct(r['ic95_inf'])}–{pct(r['ic95_sup'])}"
def pick(dim,co='DOCUMENTAL_20DEZ'):return sorted([r for r in R if r['coorte']==co and r['dimensao']==dim and r['sinais_avaliados']],key=lambda x:-x['taxa_acerto'])
pdfmetrics.registerFont(TTFont('DV','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'));pdfmetrics.registerFont(TTFont('DVB','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
styles=getSampleStyleSheet();styles.add(ParagraphStyle(name='BodyDV',fontName='DV',fontSize=9,leading=13,spaceAfter=7));styles.add(ParagraphStyle(name='HeadDV',fontName='DVB',fontSize=17,leading=22,spaceAfter=12));styles.add(ParagraphStyle(name='SubDV',fontName='DVB',fontSize=11,leading=15,spaceBefore=9,spaceAfter=6));styles.add(ParagraphStyle(name='CellDV',fontName='DV',fontSize=7.5,leading=10))
def para(t):return Paragraph(html.escape(str(t)),styles['BodyDV'])
def table(headers,rows,widths=None):
 data=[[Paragraph(html.escape(str(x)),styles['CellDV']) for x in row] for row in [headers]+rows];t=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT');t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e8eef3')),('VALIGN',(0,0),(-1,-1),'TOP'),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f6f8fa')]),('BOTTOMPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),5),('LINEBELOW',(0,0),(-1,0),.6,colors.HexColor('#75879a'))]));return t
def pdf(name,title,items):
 def footer(c,d):c.setFont('DV',7);c.drawString(30,20,'F360 | Pesquisa documental | Modelos preservados | 21/12/2026 BRT');c.drawRightString(810,20,str(d.page))
 doc=SimpleDocTemplate(str(P/name),pagesize=landscape(A4),rightMargin=30,leftMargin=30,topMargin=28,bottomMargin=35);doc.build([Paragraph(title,styles['HeadDV'])]+items,onFirstPage=footer,onLaterPages=footer)
limits='Wilson por sinal;bootstrap5000 reamostragens por partida,seed20261220,quando>=10jogos. Abaixo de30 partidas,IC por partida é exploratório;grupos com2–5jogos não recebem IC cluster. Rankings e múltiplas comparações são descritivos. Frequência histórica não é probabilidade calibrada;taxa de acerto não demonstra rentabilidade.'
status='Liquidação estatística completa dos186sinais de20/12;documentação condicionada. Foram recuperadas204células em extratos do chat com timestamp referido02:00:45Z,sem exportação nativa. Médias originais eversão/hash exatos da base não foram recuperados. O mapa individual das94 classificações preliminares continua ausente;comparações anteriores individuais permanecem N/D.'
def rt(dim,co='DOCUMENTAL_20DEZ'):
 return [[r['grupo'],r['partidas'],r['sinais_avaliados'],r['acertos'],r['erros'],pct(r['taxa_acerto']),ic(r)] for r in pick(dim,co)]
headers=['Segmento','Jogos','Sinais','Acertos','Erros','Taxa','Wilson95'];widths=[200,45,50,55,55,85,200]
g=pick('GERAL')[0];cg=pick('GERAL','DOCUMENTAL_12_20_SEM18')[0]
report=[para(status),para('Universo confirmado:17 confrontos nominais,quatro ligas,204células,186sinais e18ABSTER. A menção a19não identifica os dois nomes adicionais e não amplia o universo.408valores individuais diretos noFlashscore;zero derivados;FT90=1T+2T,alvo≤finalizações e não negatividade conferidos. Todos17IDs novos foram integrados;5996→6013.'),table(headers,rt('metodo')+rt('GERAL'),widths),Spacer(1,10),para('Elite foi preservado pelas estrelas explicitamente recuperadas:116sinais;convencional70. Sunderland:O1,5golsFT70% convencional eU2,5gols2T90% Elite;ambos acertos. Sem dupla contagem.'),Paragraph('Preliminar reavaliado',styles['SubDV']),para('O recorte preliminar descrito comoFT de todos os mercados e somente gols em1T/2T contém94sinais. Revalidação:84acertos/10erros,contra82/12declarados. O restante92sinais teve84acertos/8erros. Sem o mapa original,não se atribui artificialmente cada mudança a uma célula. Sunderland no mesmo recorte passou de4/1a5/0;Getafe de3/2a4/1,conforme resumos recuperados;as células responsáveis não estão documentalmente identificadas no preliminar.'),table(headers,rt('liga'),widths),PageBreak(),Paragraph('Mercados,períodos e lados',styles['SubDV'])]
for dim in ['mercado','periodo','direcao','frequencia']:
 report += [table(headers,rt(dim),widths),Spacer(1,10)]
report += [para(limits),para('A matriz de20/12 utilizaOver/Under e estrelaElite porfrequência,conforme legenda dochat. O replay histórico usa gradeOver e critériosElite com margem. Assim,comparar percentuais entre datas/métodos não demonstra superioridade de um modelo estável nem paridade com o motor oficial. Bloqueio de recência mantido;0apostas comprovadas.')]
pdf('RELATORIO_FECHAMENTO_20DEZ2026.pdf','F360 —20/12/2026: resultado revalidado e limites documentais',report)
cons=[para('Consolidado documental revalidado,excluindo18/12 por ausência de linhas,simulação tardia17/12 e23sinais dos jogos sauditas adiados. Os23adiados e1ABSTERassociado mantêm seu controle histórico,sem atualização de realização nesta missão.'),table(['Coorte','Acertos','Erros','Sinais','Taxa','Wilson95'],[['12–19 sem18',844,342,1186,'71,16%','68,52%–73,67%'],['20/12',168,18,186,pct(g['taxa_acerto']),ic(g)],['12–20 sem18',1012,360,1372,pct(cg['taxa_acerto']),ic(cg)]],[230,70,70,80,80,190]),Spacer(1,10),table(headers,rt('metodo','DOCUMENTAL_12_20_SEM18'),widths),para('128partidas avaliadas;165ABSTERregistrados,incluindo1adiado. IC95 bootstrap por partida no total: '+pct(cg['ic95_cluster_inf'])+'–'+pct(cg['ic95_cluster_sup'])+'.'),para(status),para(limits),para('A soma é documental e descritiva,com heterogeneidade de linhas,lados e critériosElite entre os registros. Não constitui coorte prospectiva homologada nem desempenho de apostas.')]
pdf('RELATORIO_CONSOLIDADO_12_A_20DEZ2026.pdf','F360 —consolidado verificado12–20/12,sem18/12',cons)
# frozen historical cohort, no replay of models.
hist=read(H/'RANKINGS_COMPLETOS.csv')
def canon(s):
 for k,v in [('premier','Premier League'),('bundes','Bundesliga'),('la liga','La Liga'),('ital','Serie A')]:
  if k in s.lower():return v
 return s
comp=[];best=[]
for lg in ['Premier League','Bundesliga','La Liga','Serie A']:
 h=next((r for r in hist if r['coorte']=='HISTORICO_ATE_11DEZ' and r['metodo']=='TOTAL_INCLUI_ELITE' and r['dimensao']=='LIGA' and canon(r['liga'])==lg),None)
 for co in ['DOCUMENTAL_12_19_SEM18','DOCUMENTAL_20DEZ']:
  rr=[r for r in pick('liga',co) if r['liga']==lg]
  if rr:rr=rr[0];comp.append(dict(liga=lg,coorte=co,jogos=rr['partidas'],sinais=rr['sinais_avaliados'],acertos=rr['acertos'],erros=rr['erros'],taxa=rr['taxa_acerto'],historico_jogos=h['partidas_avaliadas'] if h else '',historico_sinais=h['sinais'] if h else '',historico_taxa=h['taxa_acerto'] if h else ''))
 mm=[r for r in pick('liga × mercado') if r['liga']==lg];mp=[r for r in pick('liga × mercado × periodo') if r['liga']==lg]
 b=max(mm,key=lambda x:x['taxa_acerto']);w=min(mm,key=lambda x:x['taxa_acerto']);best.append(dict(liga=lg,melhor_mercado=b['mercado'],melhor_taxa=b['taxa_acerto'],pior_mercado=w['mercado'],pior_taxa=w['taxa_acerto'],melhor_combinacao=max(mp,key=lambda x:x['ic95_inf'])['grupo'],criterio_consistencia='LimiteWilson inferior descritivo;amostras pequenas'))
for fn,rows in [('COMPARATIVO_POPULACOES.csv',comp),('MELHORES_PIORES_POR_LIGA.csv',best)]:
 with (P/fn).open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
items=[para('Três populações separadas:histórico retrospectivo anterior a12/12;documental12–19 sem18;e20/12. Auditoria preservada4.775jogos/49.062sinais;comparação usa o estrato anterior a12/12(4.688jogos/48.118sinais),evitando sobreposição.'),table(['Liga','Coorte','Jogos','Sinais','Taxa','Histórico jogos/sinais','Taxa histórica'],[[r['liga'],r['coorte'],r['jogos'],r['sinais'],pct(r['taxa']),str(r['historico_jogos'])+'/'+str(r['historico_sinais']),pct(float(r['historico_taxa']))] for r in comp],[115,200,45,55,75,130,70]),Paragraph('Melhores e piores mercados de20/12',styles['SubDV']),table(['Liga','Melhor observado','Pior observado','Combinação com maior limiteWilson'],[[r['liga'],r['melhor_mercado']+' '+pct(r['melhor_taxa']),r['pior_mercado']+' '+pct(r['pior_taxa']),r['melhor_combinacao']] for r in best],[120,175,175,250]),para('Elite e convencional,sinaisOver eUnder e grades de linhas diferem entre fontes. O histórico retrospectivo fornecido gera somenteOver:nenhuma referênciaUnder foi criada. Não há evidência para comparar a estabilidade históricaUnder deBrighton com uma coorteUnder inexistente.'),para('Pontos de atenção solicitados:escanteiosPremierLeague,finalizaçõesSerieA,golsBundesliga,chutes no golLaLiga aparecem discriminados na tabela completa por liga×mercado×período doXLSX. Resultados de20/12 porliga têm apenas3a5partidas;episódios recentes não validam filtros. Desagregação temporal e por temporada histórica permanece preservada nos relatórios anteriores,sem recalcular modelos.'),para(limits)]
# Focos solicitados e estabilidade temporal, usando exclusivamente tabelas historicas preservadas.
focus=[('Premier League','Escanteios'),('Serie A','Finalizações'),('Bundesliga','Gols'),('La Liga','Chutes no gol')];fr=[];temporal=[]
for lg,mk in focus:
 hr=next((r for r in hist if r['coorte']=='HISTORICO_ATE_11DEZ' and r['metodo']=='TOTAL_INCLUI_ELITE' and r['dimensao']=='LIGA_MERCADO' and canon(r['liga'])==lg and r['mercado']==mk),None)
 if hr:fr.append([lg,mk,'Histórico até11/12',hr['sinais'],pct(float(hr['taxa_acerto'])),str(hr['erros'])])
 for co in ['DOCUMENTAL_12_19_SEM18','DOCUMENTAL_20DEZ']:
  rr=next((r for r in pick('liga × mercado',co) if r['liga']==lg and r['mercado']==mk),None)
  if rr:fr.append([lg,mk,co,rr['sinais_avaliados'],pct(rr['taxa_acerto']),rr['erros']])
 months=[r for r in hist if r['coorte']=='HISTORICO_ATE_11DEZ' and r['metodo']=='TOTAL_INCLUI_ELITE' and r['dimensao']=='MENSAL' and canon(r['liga'])==lg and int(r['partidas_avaliadas'])>=30 and r['taxa_acerto']]
 seasons=[r for r in hist if r['coorte']=='HISTORICO_ATE_11DEZ' and r['metodo']=='TOTAL_INCLUI_ELITE' and r['dimensao']=='TEMPORADA' and canon(r['liga'])==lg and r['taxa_acerto']]
 cells=[r for r in A if r['liga']==lg and r['resultado'] in ['ACERTO','ERRO']];pp=[]
 for period in ['FT','1T','2T']:
  rr=[r for r in cells if r['periodo']==period];a=sum(r['resultado']=='ACERTO' for r in rr);pp.append((a/len(rr),period,len(rr)))
 hi=max(pp);lo=min(pp);temporal.append([lg,hi[1]+' '+pct(hi[0])+f' n={hi[2]}',lo[1]+' '+pct(lo[0])+f' n={lo[2]}',str(len(months))+' meses; '+(pct(min(float(r['taxa_acerto']) for r in months))+'–'+pct(max(float(r['taxa_acerto']) for r in months)) if months else 'N/D'),'; '.join(r['temporada']+':'+pct(float(r['taxa_acerto'])) for r in seasons)])
items += [PageBreak(),Paragraph('Mercados prioritários: três populações separadas',styles['SubDV']),table(['Liga','Mercado','Coorte','Sinais','Taxa','Erros'],fr,[110,110,230,60,90,60]),Paragraph('Períodos recentes e variação histórica',styles['SubDV']),table(['Liga','Melhor período20','Pior período20','Histórico mensal >=30jogos','Temporadas históricas'],temporal,[105,145,145,170,195]),para('Faixas mensais são descritivas,dependem da composição e não são testes de estabilidade. Taxas por temporada usam o histórico até11/12; não foram recalibradas após observar20/12. Em empates de períodos, a tabela mostra uma combinação empatada; consultar todos os valores noXLSX.')]
pdf('DIAGNOSTICO_HISTORICO_POR_LIGA.pdf','F360 —comparação histórica e documental por liga',items)
# detailed error investigation.
br=D['brighton'];errors=[r for r in br if r['resultado']=='ERRO']
errlines='\n'.join(f"|{r['mercado']}|{r['periodo']}|{r['direcao']} {r['linha']}|{r['frequencia']}/10|{r['total_real']}|{r['distancia_real_linha']}|{r['metodo']}|{r['media_reconstruida_snapshot5996']:.1f}|" for r in errors)
learn=f'''# F360 —aprendizagem20/12/2026\n\n{status}\n\n## Brighton×Ipswich\n\nResultado4–0;11sinais avaliados:6acertos/5erros(54,55%;Wilson28,01–78,73%),1ABSTER. Over6/6;Under0/5. Convencional0/1;Elite6/10. As quatro linhas prioritárias foram confirmadas em extratos originais:U3,5golsFT;U2,5gols2T;U10,5alvoFT;U11,5escanteiosFT.Todas erraram. Também errouU6,5alvo2T.\n\n|Mercado|Período|Linha|Frequência|Real|Real−linha|Método|Média reconstruída|\n|---|---|---|---|---|---|---|---|\n{errlines}\n\nAs11frequências recuperadas coincidem com as10observações históricas reconstruídas do snapshot5996. A observação mais recente éde13/12,defasagem7dias.Amplitudes no realizado:32finalizações,13chutes no gol,13escanteios;contra médias reconstruídas26,6/7,8/8,6. Essas médias são diagnóstico separado,não substituem médias originais ausentes. As janelas completas com adversários,mandante/visitante eIDs estão noXLSX.\n\nEvento comprovado no sumárioFlashscore:LeifDavis(Ipswich) substituído porIssahakuFatawu aos20min por lesão. Não há demonstração de que essa ocorrência tenha causado os erros.Narrativa de falta dizendo que casos parecidos recebem vermelho não é prova de expulsão;notícias antigas de pênaltis não pertencem a esta partida. Não se atribuiu causalidade.\n\nTodos os cinco erros sãoUnder,masum jogo não demonstra padrão estável. O histórico retrospectivo dePremierLeague oferece apenasOver e não permite comparaçãoUnder simétrica.As linhas20/12 vêm de grade e seleção documental distintas da auditoria histórica;Eliteporfrequência nochat não prova paridade com Eliteoriginal que inclui margem.\n\n## Sunderland e preliminar\n\nO1,5golsFT70% éconvencional;U2,5gols2T90% éElite.Ambos acertos. O recorteFT+gols por tempo tem94sinais,revalidado84A10E,contra82A12E preliminares. As92pendências tiveram84A8E. Sunderland4/1→5/0eGetafe3/2→4/1 no recorte descrito,são diferenças de totais por jogo;sem mapa anterior não se inventa a célula responsável.\n\n## Metodologia e aprendizagem\n\n{limits}\n\nAmostra20/12:17partidas,186sinais. Frequências eElite são seleções documentais;não há otimização,nova previsão ou ajuste para acertar jogos encerrados. Controle de recência,linhas congeladas e separação das populações mantidos. A comparaçãoOver/Under é observacional:composição de mercados/linhas diferente e dependência por jogo impedem causalidade.\n\n## Limites documentais\n\n204células recuperadas por extratos;sem exportação nativa,medias originais ou hash da base usada. A referência agregada dizF360atualizada e5jogos/equipe.Não se atribui automaticamente hash5996à mensagem sem prova. O mapa94preliminares não foi recuperado.17confrontos confirmados;dois supostos nomes da menção19não foram encontrados. As lacunas não foram preenchidas com valores sintéticos.\n\nBase5996+17=6013,55colunas,prefixo anterior idêntico.Nenhum modeloLV4/Elite,Radar,Android,produção ou659registros pessoais alterado.Bloqueio mantido;sem merge,deploy,treino,filtros,promoção ouROI.Apostas reais não comprovadas.\n'''
(P/'RELATORIO_APRENDIZAGEM.md').write_text(learn)
# graphs with confidence intervals and sample labels
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False})
from matplotlib.backends.backend_pdf import PdfPages
with PdfPages(P/'GRAFICOS_DESEMPENHO.pdf') as pp:
 for dim in ['metodo','liga','mercado','periodo','direcao','frequencia','linha']:
  rr=pick(dim);fig,ax=plt.subplots(figsize=(12,max(4,.43*len(rr)+1.8)))
  for i,r in enumerate(rr):
   p=r['taxa_acerto']*100;ax.barh(i,p,color='#219653');ax.barh(i,100-p,left=p,color='#d44444');ax.errorbar(p,i,xerr=[[max(0,(r['taxa_acerto']-r['ic95_inf'])*100)],[max(0,(r['ic95_sup']-r['taxa_acerto'])*100)]],fmt='o',color='black',capsize=3,markersize=3)
   if r['ic95_cluster_inf'] is not None:ax.plot([r['ic95_cluster_inf']*100,r['ic95_cluster_sup']*100],[i+.17,i+.17],color='#2463a1',lw=2)
   ax.text(102,i,f"{pct(r['taxa_acerto'])} n={r['sinais_avaliados']} {r['acertos']}A/{r['erros']}E",va='center',fontsize=8)
  ax.set_yticks(range(len(rr)),[r['grupo'] for r in rr]);ax.invert_yaxis();ax.set_xlim(0,153);ax.set_xticks([0,25,50,75,100]);ax.axvline(50,ls='--',color='gray');ax.set_title('20/12 —'+dim,loc='left');ax.set_xlabel('Verde:acertos | Vermelho:erros | Preto:Wilson95 | Azul:bootstrap por partida');fig.text(.02,.01,'Amostras pequenas;documental condicionado;sem promoção de filtros.',fontsize=8);fig.tight_layout(rect=(0,.04,1,1));fig.savefig(P/('RANKING_'+dim.upper()+'.png'),dpi=150);pp.savefig(fig);plt.close(fig)
print('4PDFs e7graficos gerados')
