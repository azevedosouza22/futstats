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
P=Path(__file__).parent;D=json.loads((P/'workbook_data.json').read_text());S=D['summary'];R=D['rankings'];A=D['audit'][:324]
H=Path('/workspace/scratch/41b66faaf8c7/outputs/f360_historica_20261218')
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def pct(x):return 'N/D' if x is None else f'{float(x)*100:.2f}%'.replace('.',',')
def ic(r):return f"{pct(r['ic95_inf'])}–{pct(r['ic95_sup'])}"
def pick(dim,co='DOCUMENTAL_19DEZ'):return sorted([r for r in R if r['coorte']==co and r['dimensao']==dim and r['sinais_avaliados']],key=lambda x:-x['taxa_acerto'])
pdfmetrics.registerFont(TTFont('DV','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'));pdfmetrics.registerFont(TTFont('DVB','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
styles=getSampleStyleSheet();styles.add(ParagraphStyle(name='BodyDV',fontName='DV',fontSize=9,leading=13,spaceAfter=7));styles.add(ParagraphStyle(name='HeadDV',fontName='DVB',fontSize=17,leading=22,spaceAfter=12));styles.add(ParagraphStyle(name='SubDV',fontName='DVB',fontSize=11,leading=15,spaceBefore=9,spaceAfter=6));styles.add(ParagraphStyle(name='CellDV',fontName='DV',fontSize=7.5,leading=10))
def para(t):return Paragraph(html.escape(str(t)),styles['BodyDV'])
def table(headers,rows,widths=None):
 data=[[Paragraph(html.escape(str(x)),styles['CellDV']) for x in row] for row in [headers]+rows];t=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT');t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e8eef3')),('VALIGN',(0,0),(-1,-1),'TOP'),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f6f8fa')]),('BOTTOMPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),5),('LINEBELOW',(0,0),(-1,0),.6,colors.HexColor('#75879a'))]));return t
def pdf(name,title,items):
 def footer(c,d):c.setFont('DV',7);c.drawString(30,20,'F360 | Pesquisa documental | Modelos preservados | 19/12/2026 BRT');c.drawRightString(810,20,str(d.page))
 doc=SimpleDocTemplate(str(P/name),pagesize=landscape(A4),rightMargin=30,leftMargin=30,topMargin=28,bottomMargin=35);doc.build([Paragraph(title,styles['HeadDV'])]+items,onFirstPage=footer,onLaterPages=footer)
limits='Wilson trata os sinais como independentes. Há dependência entre mercados e períodos da mesma partida. Bootstrap de 5.000 reamostragens por partida, semente20261219, somente com20 ou mais jogos; resultados com menos de30 partidas exigem cautela. Comparações múltiplas são exploratórias; não há demonstração de superioridade ou rentabilidade.'
status='Fechamento operacional PARCIAL: estatísticas completas, mas faltam as linhas originais de18/12 e o mapa individual das127 classificações preliminares de19/12. As267 linhas dos jogos concluídos de19/12 foram liquidadas diretamente, sem reutilizar resultados preliminares.'
# 18
m18=[json.loads(f.read_text()) for f in (P/'coletas').glob('*.json') if json.loads(f.read_text())['data']=='2026-12-18']
pdf('RELATORIO_FECHAMENTO_18DEZ2026.pdf','18/12/2026 — recuperação estatística; fechamento documental parcial',[para('Cinco partidas recuperadas;120 valores individuais diretos, FT90/1T/2T. Nenhuma estatística foi preenchida por diferença ou zero presumido.'),table(['ID','Confronto','Resultado FT'],[[m['id'],m['mandante']+' × '+m['visitante'],' × '.join(map(str,m['FT']['gols']))] for m in m18],[90,470,150]),Spacer(1,12),para('A agenda recuperada informa60 indicadores,45 sinais incluindo10 Elite e15 abstenções. A matriz original por partida/célula não foi encontrada no HUB, Drive, Library ou contexto consultado. Esses totais agregados não permitem identificar linhas, Elite ou ABSTER individualmente. As60 oportunidades permanecem N/D documental, sem fabricar previsões retrospectivas.'),para('As cinco partidas completas são elegíveis para integração estatística na base. Nenhum acerto/erro de18/12 foi incorporado ao consolidado. Não há comprovação de apostas ou odds; ROI não calculado.')])
rows=[]
for met in ['LV4_CONVENCIONAL','ELITE']:
 r=next(x for x in pick('metodo') if x['metodo']==met);rows.append([met,r['partidas'],r['acertos'],r['erros'],pct(r['taxa_acerto']),ic(r)])
g=pick('GERAL')[0];rows.append(['TOTAL (Elite uma vez)',g['partidas'],g['acertos'],g['erros'],pct(g['taxa_acerto']),ic(g)])
items=[para(status),table(['Método','Jogos','Acertos','Erros','Taxa','Wilson95'],rows,[180,55,65,65,85,180]),Spacer(1,12),para('25 partidas encerradas;600 valores individuais validados.267 sinais avaliados,33 ABSTER nos jogos concluídos e1 ABSTER em jogo adiado.23 sinais adiados separados (19 convencionais e4 Elite); nenhum VOID por adiamento. Sem N/D estatístico nos jogos concluídos.'),para('O estudo original foi publicado no GitHub em19/12 às09:19:55Z, antes do primeiro horário previsto10:30Z. Trata-se de comprovação documental datada no Git; não equivale a timestamp nativo homologado. Bloqueio de recência e0 SELECIONAR preservados.'),para('As140 pendências estatísticas foram eliminadas. Não foi recuperado o mapa que identifica as127 classificações preliminares; portanto a conciliação individual anterior permanece N/D. A nova liquidação não presume que86 acertos/41 erros estejam corretos.'),Paragraph('Ranking por liga',styles['SubDV']),table(['Liga','Jogos','A','E','Taxa','Wilson95'],[[r['grupo'],r['partidas'],r['acertos'],r['erros'],pct(r['taxa_acerto']),ic(r)] for r in pick('liga')],[190,50,45,45,90,200]),PageBreak(),Paragraph('Mercados e períodos',styles['SubDV'])]
for dim in ['mercado','periodo','frequencia','direcao']:
 items+=[table([dim,'Jogos','A','E','Taxa','Wilson95'],[[r['grupo'],r['partidas'],r['acertos'],r['erros'],pct(r['taxa_acerto']),ic(r)] for r in pick(dim)],[190,50,45,45,90,200]),Spacer(1,10)]
items+=[para(limits),para('Al Riyadh ×Al Hilal eAl Ittihad ×Al Shabab: agenda oficial SAFF indexada e páginas de clubes indicam21/12. O calendário legado mantém19/12 e existe divergência20:00/20:30 no horário saudita do Ittihad. A tela atual da SAFF mostrou No fixtures in this round. Essa limitação foi registrada; não se homologou horário final.')]
pdf('RELATORIO_FECHAMENTO_19DEZ2026.pdf','19/12/2026 — liquidação dos jogos concluídos',items)
cg=pick('GERAL','DOCUMENTAL_12_17_MAIS_19_SEM_18')[0]
pdf('RELATORIO_CONSOLIDADO_12_A_19DEZ2026.pdf','12–19/12 — consolidado verificado, com18/12 pendente',[para(status),table(['Coorte','Acertos','Erros','Avaliados','Taxa','Wilson95'],[['12–17 confirmado',651,268,919,'70,84%','67,82%–73,68%'],['19/12 jogos concluídos',193,74,267,pct(g['taxa_acerto']),ic(g)],['Soma verificada SEM18/12',844,342,1186,pct(cg['taxa_acerto']),ic(cg)]],[230,70,70,80,80,190]),para('111 partidas distintas avaliadas. As cinco partidas de18/12 não entram na taxa sem linhas originais.23 sinais adiados não entram no denominador;34 ABSTER de19/12 incluem1 em jogo adiado.113 ABSTER anteriores +34 registrados=147; apenas146 pertencem aos jogos já encerrados.'),para('IC95 bootstrap por partida no consolidado: '+pct(cg['ic95_cluster_inf'])+'–'+pct(cg['ic95_cluster_sup'])+'.'),para(limits),para('Histórico retrospectivo, documentos recentes e simulações tardias permanecem separados. Apostas executadas não foram comprovadas nesta missão; não se apresenta ROI.')])
# League comparison: historical source already frozen, never rerun.
hist=read(H/'RANKINGS_COMPLETOS.csv');best=read(H/'MELHORES_PIORES_POR_LIGA.csv')
def lname(s):
 s=s.lower()
 for k,v in [('premier','Premier League'),('bundes','Bundesliga'),('liga espanh','La Liga'),('la liga','La Liga'),('ital','Serie A Italia'),('erediv','Eredivisie'),('turq','Super Lig Turquia'),('portug','Liga Portugal')]:
  if k in s:return v
 return s
comparison=[]
for r in pick('liga'):
 hh=next((h for h in hist if h['coorte']=='HISTORICO_ATE_11DEZ' and h['metodo']=='TOTAL_INCLUI_ELITE' and h['dimensao']=='LIGA' and lname(h['liga'])==r['liga']),None)
 comparison.append(dict(liga=r['liga'],recente_jogos=r['partidas'],recente_acertos=r['acertos'],recente_erros=r['erros'],recente_taxa=r['taxa_acerto'],historico_jogos=hh['partidas_avaliadas'] if hh else 'N/D',historico_sinais=hh['sinais'] if hh else 'N/D',historico_taxa=hh['taxa_acerto'] if hh else 'N/D'))
with (P/'COMPARATIVO_HISTORICO_RECENTE.csv').open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,list(comparison[0]));w.writeheader();w.writerows(comparison)
items=[para('Auditoria histórica preservada:4.775 partidas elegíveis e49.062 sinais retrospectivos. Comparação usa o estrato anterior a12/12 (4.688 partidas/48.118 sinais), evitando sobreposição com os fechamentos recentes. Regras e grades históricas não são necessariamente idênticas às linhas documentais expandidas de19/12; diferenças não provam mudança causal de desempenho.'),table(['Liga','Jogos19','Sinais19','Taxa19','Jogos históricos','Sinais históricos','Taxa histórica'],[[r['liga'],r['recente_jogos'],r['recente_acertos']+r['recente_erros'],pct(r['recente_taxa']),r['historico_jogos'],r['historico_sinais'],pct(float(r['historico_taxa'])) if r['historico_taxa']!='N/D' else 'N/D'] for r in comparison],[180,65,65,90,90,90,100]),Paragraph('Melhor e pior mercado observado em19/12',styles['SubDV'])]
bw=[]
for lg in sorted({r['liga'] for r in A}):
 rr=[r for r in pick('liga × mercado') if r['liga']==lg]
 if rr:
  b=max(rr,key=lambda r:r['taxa_acerto']);w=min(rr,key=lambda r:r['taxa_acerto']);bw.append([lg,b['mercado']+' '+pct(b['taxa_acerto'])+f" n={b['sinais_avaliados']}",w['mercado']+' '+pct(w['taxa_acerto'])+f" n={w['sinais_avaliados']}"])
items+=[table(['Liga','Maior taxa de acertos','Menor taxa de acertos'],bw,[180,290,290]),para('Todas as ligas de19/12 têm apenas2 a5 partidas: nenhum ranking por liga sustenta superioridade estatística. As tabelas completas por mercado/período e método estão no XLSX.'),para(limits)]
pdf('DIAGNOSTICO_POR_LIGA.pdf','Diagnóstico por liga — histórico separado do documental',items)
# Turkish audit narrative.
t=D['turkey'];cnt=collections.Counter((r['mercado'],r['resultado']) for r in t)
learn=f'''# Aprendizagem F360 —18 e19/12/2026\n\n{status}\n\n## Liga turca\n\nTrês partidas,32 sinais:10 acertos e22 erros (31,25%;Wilson17,95%–48,57%). Convencional9/28;Elite1/4. O preliminar3/16 não corresponde ao universo completo; sem mapa individual não se afirma quais classificações mudaram.\n\nKonyaspor ×Eyupspor:1 acerto/9 erros. Basaksehir ×Erzurumspor:3/9. Galatasaray ×Alanyaspor:6/4. Cada linha, frequência, média congelada, resultado e distância estão em DIAGNOSTICO_TURQUIA_LINHAS.csv e no XLSX. As32 frequências e médias congeladas coincidiram com a reconstrução dos10 jogos disponíveis por confronto (arredondamento deuma casa). A última observação era de12 ou13/12:6–7 dias de defasagem, sem evidência suficiente de causalidade. Gols tiveram7 erros em9 sinais;FT8/10,1T7/10 e2T7/12. As janelas de cinco partidas por equipe são reconstruções do snapshot5966, não prova de disponibilidade vintage. Diferenças de amostra ou frequência são registradas sem corrigir as previsões.\n\nHistórico anterior a12/12: apenas7 partidas elegíveis e79 sinais,58 acertos/21 erros(73,42%). O contraste com três jogos atuais não estabelece causalidade ou justifica excluir a liga. Sinais da mesma partida são dependentes. Eventos excepcionais não foram autenticados suficientemente para explicar os erros turcos; ausência de evento capturado não significa ausência no jogo.\n\n## Recência, linha e qualidade\n\nA desatualização é descrita pelas datas históricas originais, sem supor causalidade. As linhas documentais incluem grade expandida e não devem ser substituídas pelas linhas do replay histórico. Chutes no gol, finalizações e escanteios foram lidos nos três períodos; todas as somas foram conferidas. Nenhum valor derivado ou zero presumido.\n\n{limits}\n\n## Experimentos e proteção\n\nNão se treinou, otimizou ou promoveu filtro. Comparações por frequência7/10 a10/10 são descritivas, sem selecionar retrospectivamente subgrupos vencedores. Não há Under no estudo original; nenhum foi criado. Não há odds/apostas comprovadas nesta missão, logo não há ROI. Modelos LV4/Elite, Radar, Android, produção e659 registros pessoais não foram alterados; bloqueio de recência mantido; sem merge/deploy.\n\n## Proveniência e lacunas\n\nEstudo19/12 Git b96751f17cd7e4c2283063924b316c8c642dc106(09:19:55Z); consulta visual Flashscore entre20/12 00:08 e00:26Z, correspondendo19/12 BRT. SAFF atual indexado21/12 versus legado19/12; tela viva sem fixtures e horário Ittihad divergente. As cinco partidas18/12 têm estatísticas completas, mas60 células sem matriz original(45 sinais/15ABSTER agregados). Falta mapa das127 classificações preliminares19/12. Não se declara fechamento documental integral.\n'''
(P/'RELATORIO_APRENDIZAGEM.md').write_text(learn)
# Graphs required horizontal green/red, Wilson and cluster.
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False})
charts=[]
for dim in ['metodo','liga','mercado','periodo','frequencia','linha']:
 rr=pick(dim);fig,ax=plt.subplots(figsize=(12,max(4,.42*len(rr)+1.8)))
 for i,r in enumerate(rr):
  p=r['taxa_acerto']*100;ax.barh(i,p,color='#219653');ax.barh(i,100-p,left=p,color='#d44444');ax.errorbar(p,i,xerr=[[(r['taxa_acerto']-r['ic95_inf'])*100],[(r['ic95_sup']-r['taxa_acerto'])*100]],fmt='o',color='black',capsize=3,markersize=3)
  if r['ic95_cluster_inf'] is not None:ax.plot([r['ic95_cluster_inf']*100,r['ic95_cluster_sup']*100],[i+.17,i+.17],color='#2463a1',lw=2)
  ax.text(102,i,f"{pct(r['taxa_acerto'])}  n={r['sinais_avaliados']}  {r['acertos']}A/{r['erros']}E",va='center',fontsize=8)
 ax.set_yticks(range(len(rr)),[r['grupo'] for r in rr]);ax.invert_yaxis();ax.set_xlim(0,152);ax.set_xticks([0,25,50,75,100]);ax.axvline(50,ls='--',color='gray');ax.set_title('19/12 — '+dim+' (Elite contada uma vez)',loc='left');ax.set_xlabel('Verde:acertos | Vermelho:erros | Preto:Wilson95 | Azul:bootstrap por partida');fig.text(.02,.01,'Amostras pequenas e dependência entre sinais; ordenação descritiva, sem promoção de filtros.',fontsize=8);fig.tight_layout(rect=(0,.04,1,1));file=P/('RANKING_'+dim.upper()+'.png');fig.savefig(file,dpi=150);charts.append((fig,file))
with PdfPages(P/'GRAFICOS_DESEMPENHO.pdf') as pp:
 for fig,file in charts:pp.savefig(fig);plt.close(fig)
print('PDFs e graficos gerados')
