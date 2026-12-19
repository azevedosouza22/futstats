from pathlib import Path
import json,csv,math,collections,datetime,hashlib,re,html
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,Image,PageBreak,KeepTogether
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.pagesizes import A4,landscape
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
O=Path(__file__).resolve().parent
D=json.loads((O/'workbook_data.json').read_text());S=D['summary'];R=D['rankings'];H='HISTORICO_ATE_11DEZ';TOTAL='TOTAL_INCLUI_ELITE'
G='#219653';RED='#d44444';NAVY='#14344f';GRAY='#e0e4e8'
plt.rcParams.update({'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'font.size':10,'figure.facecolor':'white','axes.titleweight':'bold','axes.titlecolor':NAVY})
short={'Primera División Argentina':'Argentina','Brasileirão Série A':'Brasileirão','Premier League inglesa':'Premier League','Ligue 1 francesa':'Ligue 1','Serie A italiana':'Serie A','La Liga espanhola':'La Liga','Eliteserien Noruega':'Eliteserien','Eredivisie Holanda':'Eredivisie','Super Lig Turquia':'Süper Lig','Superliga Dinamarca':'Dinamarca'}
def pct(x,d=2):return 'N/D' if x is None else f'{100*x:.{d}f}%'.replace('.',',')
def num(x):return f'{x:,}'.replace(',','.')
def ci(r,cluster=False):return f"{pct(r['ic95_cluster_inf' if cluster else 'ic95_inf'])} a {pct(r['ic95_cluster_sup' if cluster else 'ic95_sup'])}" if r['ic95_cluster_inf' if cluster else 'ic95_inf'] is not None else 'N/D'
def select(co=H,met=TOTAL,dim='LIGA'):return [r for r in R if r['coorte']==co and r['metodo']==met and r['dimensao']==dim]
def drawbars(rows,title,file,label=lambda r:short.get(r.get('liga',''),r.get('liga','')),note=''):
 rr=sorted(rows,key=lambda r:-(r['taxa_acerto'] if r['taxa_acerto'] is not None else -1));fig,ax=plt.subplots(figsize=(14,max(4, .55*len(rr)+1.8)))
 for i,r in enumerate(rr):
  p=r['taxa_acerto'];small=r['partidas_avaliadas']<30
  if p is None:ax.barh(i,100,color=GRAY,height=.62);text='Sem sinais elegíveis'
  else:
   ax.barh(i,p*100,color=G,height=.62);ax.barh(i,(1-p)*100,left=p*100,color=RED,height=.62)
   ax.errorbar(p*100,i,xerr=[[(p-r['ic95_inf'])*100],[(r['ic95_sup']-p)*100]],fmt='o',color='black',capsize=3,markersize=3,zorder=5)
   if r['ic95_cluster_inf'] is not None:ax.plot([r['ic95_cluster_inf']*100,r['ic95_cluster_sup']*100],[i+.14,i+.14],color='#285d9e',lw=2,zorder=6)
   text=f"{pct(p)}   n={num(r['sinais'])}   {r['acertos']} A / {r['erros']} E"+('   AMOSTRA PEQUENA' if small else '')
  ax.text(102,i,text,va='center',fontsize=9)
 ax.set_yticks(range(len(rr)),[label(r) for r in rr]);ax.invert_yaxis();ax.set_xlim(0,158);ax.set_xticks([0,25,50,75,100]);ax.set_xticklabels(['0%','25%','50%','75%','100%']);ax.axvline(50,color='#747d86',ls='--',lw=.9);ax.set_xlabel('Acertos em verde e erros em vermelho. Ponto/IC preto: Wilson95. Traço azul: IC por partida.');ax.set_title(title,loc='left',pad=20,fontsize=15)
 fig.text(.015,.014,note,fontsize=9,color='#4d5962');fig.tight_layout(rect=(0,.045,1,1));fig.savefig(O/file,dpi=170);plt.close(fig)
drawbars(D['leagues'],'Desempenho por liga - reprodução histórica até 11/12/2026','RANKING_VISUAL_LIGAS_IC95.png',note='A ordem é descritiva. Liga Europa sem temporada/janela. Turquia, Holanda e Dinamarca têm só 7, 7 e 9 jogos elegíveis.')
drawbars(select('RETROSPECTIVO_TOTAL'), 'Todas as partidas elegíveis até 17/12/2026 - retrospectiva','RANKING_TODAS_PARTIDAS.png',note='Inclui replay de dezembro. Não somar aos resultados documentais de 12 a 17/12.')
drawbars(select(dim='MERCADO'),'Mercados - reprodução histórica até 11/12/2026','RANKING_MERCADOS.png',label=lambda r:r['mercado'],note='Taxas sobre linhas diferentes. Comparação descritiva, sem odds ou rentabilidade.')
drawbars(select(dim='PERIODO'),'Períodos - reprodução histórica até 11/12/2026','RANKING_PERIODOS.png',label=lambda r:r['periodo'])
drawbars([r for r in select(dim='FREQUENCIA') if r.get('frequencia')!='SEM_SINAL'],'Frequência observada na amostra histórica','RANKING_FREQUENCIAS.png',label=lambda r:r['frequencia'],note='7/9, 8/9 e 9/9 não foram convertidos para décimos. Frequência não é probabilidade calibrada.')
leagueorder=[r['liga'] for r in D['leagues']];markets=['Gols','Finalizações','Chutes no gol','Escanteios'];periods=['FT','1T','2T']
def heat(combos,file,title):
 fig,ax=plt.subplots(figsize=(18 if combos else 10,9.5));cols=[(m,p) for m in markets for p in periods] if combos else [(m,None) for m in markets];vals=np.full((len(leagueorder),len(cols)),3)
 lookup={(r.get('liga'),r.get('mercado'),r.get('periodo')):r for r in select(dim='LIGA_MERCADO_PERIODO' if combos else 'LIGA_MERCADO')}
 for i,lg in enumerate(leagueorder):
  for j,(m,p) in enumerate(cols):
   r=lookup.get((lg,m,p));small=not r or r['sinais']<30 or r['partidas_avaliadas']<10
   if not small:vals[i,j]=2 if r['taxa_acerto']>=.8 else 1 if r['taxa_acerto']>=.6 else 0
   text=(f"{pct(r['taxa_acerto'],1)}\nn={r['sinais']}" if r and r['sinais'] else 'N/D')
   ax.text(j,i,text,ha='center',va='center',fontsize=8.5 if combos else 10,color='#172631')
 ax.imshow(vals,cmap=ListedColormap(['#f4aaaa','#ffed9b','#a1d8b0',GRAY]),vmin=0,vmax=3,aspect='auto');ax.set_yticks(range(len(leagueorder)),[short.get(l,l) for l in leagueorder]);ax.set_xticks(range(len(cols)),[(m.replace('Finalizações','Finaliz.').replace('Chutes no gol','No gol')+'\n'+p) if combos else m for m,p in cols]);ax.tick_params(length=0)
 ax.set_xticks(np.arange(-.5,len(cols),1),minor=True);ax.set_yticks(np.arange(-.5,len(leagueorder),1),minor=True);ax.grid(which='minor',color='white',linewidth=2);ax.tick_params(which='minor',length=0);ax.set_title(title,loc='left',pad=22,fontsize=15)
 fig.text(.02,.02,'Verde: >=80%. Amarelo: 60% a <80%. Vermelho: <60%. Cinza: <30 sinais ou <10 jogos, ou ausência.\nCores apenas descritivas. Toda célula informa o número de sinais. Universo histórico até 11/12.',fontsize=10);fig.tight_layout(rect=(0,.07,1,1));fig.savefig(O/file,dpi=170);plt.close(fig)
heat(False,'MAPA_CALOR_MERCADOS.png','Taxa de acerto por liga e mercado')
heat(True,'MATRIZ_DESEMPENHO_MAPA_CALOR.png','Taxa de acerto por liga, mercado e período')
# Comparacao de mesmas celulas: preserva os estudos originais mesmo quando linhas/janelas diferem.
replay={(r['id'],r['mercado'],r['periodo']):r for r in D['individual'] if r['coorte']=='REPLAY_12_17'}
comparison=[]
for d in D['recent']:
 r=replay[(d['id'],d['mercado'],d['periodo'])]
 comparison.append(dict(id=d['id'],mercado=d['mercado'],periodo=d['periodo'],linha_documental=d['linha'],linha_grade_original=r['linha'],frequencia_documental=d['frequencia'],frequencia_replay=r['frequencia'],metodo_documental=d['metodo'],metodo_replay=r['metodo'],resultado_documental=d['resultado'],resultado_replay=r['resultado'],mesma_linha=int(d['linha']==r['linha']),mesma_frequencia=int(d['frequencia']==r['frequencia'])))
with (O/'COMPARACAO_DOCUMENTAL_VS_REPLAY.csv').open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,list(comparison[0]));w.writeheader();w.writerows(comparison)
different=sum(not x['mesma_linha'] for x in comparison);diffreq=sum(not x['mesma_frequencia'] for x in comparison)
method='''# Metodologia de reprodução temporal

Auditoria de 18/12/2026. Protocolo PROTOCOLO.json persistido antes da execução, com hash registrado no checkpoint. A base fonte de 5.966 partidas e 55 colunas permanece byte a byte preservada. SHA-256: a1791b8c27549a9754cb8c9baf6ff38329e5fa35a529647b6380489968bc417e.

## Fontes e versões

- LV4: commit 6ef66d14, src/radarV4LabToday.ts, função analyzeV4Fixture.
- Controle temporal: mesmo commit, src/model.ts, researchDateBefore. Uma observação entra somente se data cadastrada e data do título são anteriores à data-alvo. Não foi usada a exceção de revisão oficial de data porque seu objeto autenticado não está no CSV.
- Elite: definição documental original em research/radar-v4-lab/LV4_ELITE_2026-11-04_TRIAGEM_BRASILEIRAO.json. É uma camada provisória documental, não um motor de produção homologado.
- Comparação recente: auditoria documental consolidada 12-17/12, recuperada sem alterar decisões, classes ou resultados. Simulação tardia excluída dessa coorte.

## Regras preservadas

Cinco partidas anteriores por equipe, mesma competição e temporada. União por ID, no mínimo oito IDs distintos e oito observações numéricas. Ordenação ascendente por data e ID. Todos os jogos do mesmo dia ficam fora da amostra. A seleção usa o maior Over da grade original com pelo menos 70% de ocorrências. Média arredondada para uma casa, como o núcleo original. Não há Under nessa regra, e nenhum foi criado.

Grade FT: gols 1,5/2,5/3,5; finalizações 20,5/22,5/24,5/26,5; alvo 5,5/6,5/7,5/8,5; escanteios 6,5/7,5/8,5/9,5.
Grade 1T: gols 0,5/1,5/2,5; finalizações 8,5/10,5/12,5; alvo 2,5/3,5/4,5; escanteios 2,5/3,5/4,5/5,5.
Grade 2T: gols 0,5/1,5/2,5; finalizações 9,5/11,5/13,5; alvo 2,5/3,5/4,5; escanteios 2,5/3,5/4,5/5,5.

Elite: linha já aprovada pelo LV4, exatamente dez observações, nove ou dez excedências e média menos linha >=0,8 gols, >=3 finalizações, >=1,5 alvo ou >=2 escanteios. A classificação Elite é subconjunto do total e excluída do convencional. A comparação não altera a linha escolhida. Margens interpretadas em aritmética decimal, sem falsos negativos de ponto flutuante.

## Identidade e qualidade

Abreviações de liga dos checkpoints foram reconciliadas apenas em uma vista analítica conforme mapeamentos documentados no HUB. Nomes de equipe usam a normalização nativa de acentos e separadores e a variante já documentada Red Bull Bragantino/RB Bragantino. Não houve correspondência aproximada ou mistura de temporadas. MAPEAMENTO_COMPETICOES.csv e CATALOGO_PARTIDAS.csv preservam rótulos originais.

All-Stars MLS excluído da competição. Dois jogos da Liga Europa sem temporada documentada e sem janela não são avaliáveis. FT90 já documentado como derivado permanece identificado, sem ser transformado em leitura direta. Prorrogação não é adicionada a FT90. Dados completos e somas coerentes não certificam identidade, data oficial, qualidade original de todos os fornecedores ou calendário completo.

## Congelamento e verificações

Fase 1 escreve PREVISOES_RETROSPECTIVAS_CONGELADAS.csv sem resultado, calcula SHA-256 e salva checkpoint. Fase 2 une os resultados e liquida as linhas fixadas. O corpo original TypeScript é executado em paralelo de conferência sobre as mesmas amostras normalizadas: 57.300 decisões comparadas, zero diferenças. Testes com alvo/mesmo dia/futuro artificiais passam nas 4.775 partidas. Adaptadores de identidade e stats foram usados, portanto isso não é homologação ponta a ponta da interface nativa. O arquivo congelado é retrospectivo, produzido em 18/12, e nunca é apresentado como registro pré-jogo real.

## Coortes e denominadores

RETROSPECTIVO_TOTAL: maior universo elegível das 5.966 partidas, até 17/12. HISTORICO_ATE_11DEZ: partição anterior ao período documental recente, usada no gráfico principal e nos mapas. REPLAY_12_17: retrospectiva com a grade original e histórico progressivamente disponível pelo critério de data. DOCUMENTAL_12_17: 86 partidas e 919 sinais originais, 651 acertos e 268 erros, preservados e separados. Os grupos se sobrepõem em jogos e não podem ser somados. A base contém 87 jogos reais no período recente, incluindo o jogo da simulação tardia; seu replay hipotético continua exclusivamente retrospectivo.

Taxa = acertos/(acertos+erros). VOID fora dessa fração. Cobertura = sinais/oportunidades elegíveis comuns, inclusive para Elite e convencional. ABSTER é a decisão de não emitir uma linha entre jogos elegíveis. N/D por falta de janela/escopo é explicitamente identificado em motivo, não representa estatística de resultado ainda pendente. A classificação de método de uma abstenção não implica que exista um sinal Elite recusado. Taxas sobre subgrupos internos também constam, sem substituir a cobertura comum.

## Incerteza e dependência

Wilson95 usa z=1,95996398454, sem correção de continuidade. IC ajustado: variância sandwich da proporção agregada, por partida, G/(G-1) * soma_g(A_g-p*N_g)^2/N^2, com quantil t de G-1 graus. Publicado para G>=30 partidas. Por baixo desse limite, N/D. Não é intervalo simultâneo nem elimina dependência entre jogos que compartilham equipes/históricos.

Sensibilidade adicional por blocos de semana civil: bootstrap percentil, 4.000 réplicas, seed 18122026 e mínimo de 20 semanas. Os contrastes Elite-convencional usam influência conjunta por partida, incluindo covariância entre grupos, e ajuste Benjamini-Hochberg apenas na família de contrastes por liga elegíveis. Rankings das muitas células são descritivos, sem teste confirmatório de superioridade. As cores não são um filtro: cinza quando <30 sinais ou <10 partidas; verde >=80%, amarelo >=60% e <80%, vermelho <60%.

## Reprodução

Executar analisar.py, paridade.mjs e relatorios.py com a base e a auditoria documental indicadas. workbook.mjs cria a planilha usando os intermediários. Scripts, protocolo, fontes fixadas e hashes acompanham a publicação. Nenhum treinamento, otimização, mudança em LV4/Elite, Radar, Android, produção ou base original. Bloqueio de recência mantido. Sem odds verificadas, não há ROI ou inferência de rentabilidade.
'''
(O/'METODOLOGIA_REPRODUCAO_TEMPORAL.md').write_text(method,encoding='utf-8')
robust=f'''# Robustez e limitações

## Universo auditado

5.966 partidas, {S['raw_labels']} rótulos originais, 15 famílias de competição (14 ligas com sinais e Liga Europa sem amostra), 24 grupos competição-temporada, dos quais 23 têm temporada explicitada. Quatro rótulos de temporada: 2025, 2025/26, 2026 e 2026/27. A elegibilidade alcança 4.775 jogos: 49.062 sinais e 8.238 ABSTER. Há 1.188 jogos sem janela e três exclusões. Suas 14.292 células N/D são não elegibilidade, não dados estatísticos novos pendentes. Zero campos estatísticos ausentes, zero IDs ou confrontos duplicados.

## Resultados e cobertura

No histórico anterior a 12/12, 4.688 jogos, 48.118 sinais: 33.943 acertos e 14.175 erros, 70,54%. IC Wilson 70,13-70,95%; IC por partida 69,89-71,19%; bootstrap semanal 69,87-71,23%. Cobertura de 85,53% entre células de jogos elegíveis e 68,21% entre todas as células cadastradas. Abstenções e falta de janela são mecanismos diferentes.

Elite: 4.695/6.036 (77,78%) ante 29.248/42.082 (69,50%) no convencional. Essa diferença é uma associação de seleções diferentes: Elite usa linhas e mercados distintos. Não estima o ganho causal de um novo filtro nem autoriza promoção. Elite ocupa apenas 10,73% das oportunidades elegíveis comuns; sua taxa interna de liquidação de 100% não significa cobertura de 100%.

## Dependência

Sinais FT/1T/2T e mercados compartilham as mesmas partidas. O IC por partida fica mais amplo que Wilson no consolidado. Jogos sucessivos também compartilham equipes e amostras L5; o bootstrap por semana avalia parte dessa dependência, mas não elimina ciclos longos, correlação entre equipes ou mudanças de elenco. Os 86 jogos documentais recentes ocupam só duas semanas civis; não há IC semanal defensável para esse recorte. Ligas com poucos jogos mantêm o IC por partida N/D.

## Amostra e estabilidade

Turquia e Holanda têm apenas sete partidas históricas elegíveis cada; Dinamarca, nove. Seus percentuais elevados ou baixos não têm robustez comparável às centenas de jogos nas demais ligas. Nenhuma conclusão de superioridade é sustentada só pela posição no ranking. A maior base disponível concentra MLS e Argentina e cobre temporadas de extensões diferentes. Média global não representa a média de uma liga típica.

EVOLUCAO_MENSAL_TEMPORADA.csv separa cada mês e temporada. CATALOGO_LIGAS_TEMPORADAS.csv mostra tamanho e cobertura. Variações mensais misturam calendário, elenco, equipes promovidas e composição dos mercados/linhas. Não foi feita imputação de escalações, lesões ou causalidade. Os grupos são comparados conjuntamente com n e IC; extremos de poucos jogos ficam cinza nos mapas.

## Integridade temporal e vintage

Há 598 alertas de data no snapshot. O controle nativo exige data cadastrada e título anteriores ao alvo. Uma sensibilidade elimina alvos e amostras com alertas, preservando 33.802 sinais e taxa de 70,64%, contra 70,54% principal. A proximidade é descritiva; as coortes mudam. A fonte é o snapshot atual: não há prova de que todos esses dados ou correções já estavam disponíveis na data histórica. Datas de jogo anteriores não comprovam disponibilidade de ingestão. Assim, esta é uma reprodução cronológica retrospectiva, não um backtest vintage autenticado. A consulta não homologou a completude de calendários.

## Comparação com 12 a 17/12

O documental permanece em 651/919, 70,84%, Elite 86/105, 81,90%. Existem {different} células com linha/abstenção diferente e {diffreq} com frequência diferente entre o documental e o replay da grade original sobre as mesmas 86 partidas. Isso inclui linhas intermediárias fora da grade original e diferenças de amostra: os estudos congelados usaram base defasada, enquanto o replay tem acesso cronológico aos jogos já integrados de dezembro. Não se substituiu nenhuma previsão antiga para aumentar os acertos.

## Erros e defasagem

Histórico agregado: gols 71,85%, finalizações 71,83%, chutes no gol 69,55% e escanteios 69,18%. Escanteios têm 3.959 erros e a maior taxa de erros (30,82%) entre esses mercados; em algumas ligas o mercado pior é outro. FT 69,00%, 1T 70,17%, 2T 72,30%. Frequências 7/10:67,16%, 8/10:72,32%, 9/10:76,28%, 10/10:80,28%. Há regressão em relação à frequência in-sample; nem 10/10 representa certeza futura. As frequências 7/9,8/9,9/9 foram preservadas separadamente.

DIAGNOSTICO_ERROS.csv mostra, por liga/mercado, médias históricas, linhas, valores realizados e gaps de recência de acertos e erros. DEFASAGEM_DESCRITIVA.csv estratifica gaps; esses grupos não são randomizados, e não permitem atribuir causalidade à defasagem. Não houve escolha de um novo limite de recência. SENSIBILIDADE_QUALIDADE.csv mantém análises de qualidade separadas das regras oficiais. Nenhum filtro foi promovido.

## Comparações múltiplas

Há milhares de cruzamentos dependentes. Não se escolheu o vencedor e depois se apresentou seu IC como se fosse confirmação independente. Os IC95 individuais não são simultâneos. A família explícita de contrastes por liga usa BH e influência conjunta por partida, mas continua exploratória, com composição diferente entre métodos. Nenhum valor-p isolado demonstra benefício operacional ou retorno financeiro.

## Pendências de homologação

- Autenticar vintage de ingestão e datas oficiais dos alertas quando necessário.
- Validar integridade dos calendários e das identidades fora da auditoria estrutural.
- Ampliar a cobertura das três ligas com apenas 7-9 jogos elegíveis e da Liga Europa sem temporada.
- Validar fora da amostra uma eventual hipótese futura, somente após autorização.

Nenhum modelo ou parâmetro foi alterado. Base 5.966 preservada. Sem promoção, treino, merge ou deploy. Sem cálculo de ROI.
'''
(O/'RELATORIO_ROBUSTEZ_E_LIMITACOES.md').write_text(robust,encoding='utf-8')
# Relatorio PDF com tabelas e graficos em paginas de dimensoes fixas.
pdfmetrics.registerFont(TTFont('DV','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'));pdfmetrics.registerFont(TTFont('DVB','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
styles=getSampleStyleSheet();styles.add(ParagraphStyle(name='TitleF',fontName='DVB',fontSize=21,leading=26,textColor=colors.HexColor(NAVY),spaceAfter=14));styles.add(ParagraphStyle(name='HeadF',fontName='DVB',fontSize=14,leading=18,textColor=colors.HexColor(NAVY),spaceAfter=10));styles.add(ParagraphStyle(name='BodyF',fontName='DV',fontSize=9.5,leading=14,spaceAfter=8));styles.add(ParagraphStyle(name='TinyF',fontName='DV',fontSize=7.5,leading=10,spaceAfter=5))
story=[];W=landscape(A4)[0]-76
def P(text,style='BodyF'):return Paragraph(text,styles[style])
def para(t):story.append(P(t))
def head(t):story.append(P(t,'HeadF'))
def page():story.append(PageBreak())
def table(headers,rows,widths=None,size=8):
 data=[[P(html.escape(str(x)),'TinyF') for x in headers]]+[[P(html.escape(str(x)),'TinyF') for x in row] for row in rows]
 tb=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT');tb.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e8eef3')),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('BOTTOMPADDING',(0,0),(-1,0),8),('TOPPADDING',(0,0),(-1,0),8),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f5f7f9')]),('LINEBELOW',(0,0),(-1,0),.5,colors.HexColor('#9caab5')),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6)]));story.append(tb);story.append(Spacer(1,9))
def image(file,height=360):
 im=Image(str(O/file));scale=min(W/im.imageWidth,height/im.imageHeight);im.drawWidth=im.imageWidth*scale;im.drawHeight=im.imageHeight*scale;story.append(im)
story.append(P('F360<br/>Auditoria histórica por liga','TitleF'));para('18 de dezembro de 2026. Pesquisa retrospectiva com regras preservadas e sem alteração dos modelos.');
tot=S['cohorts']['RETROSPECTIVO_TOTAL'][TOTAL];hist=S['cohorts'][H][TOTAL];doc=S['cohorts']['DOCUMENTAL_12_17'][TOTAL]
table(['Universo','Partidas avaliadas','Sinais','Acertos','Erros','Taxa','IC95 Wilson'],[[label,num(r['partidas_avaliadas']),num(r['sinais']),num(r['acertos']),num(r['erros']),pct(r['taxa_acerto']),ci(r)] for label,r in [('Retrospectivo completo',tot),('Histórico anterior a 12/12',hist),('Documental real 12-17/12',doc)]],[140,95,70,70,70,70,150])
para('Base catalogada: <b>5.966 partidas</b>, 15 famílias de competição, 14 com sinais e 24 grupos competição-temporada. Há 1.188 jogos sem janela mínima e três exclusões. A base original segue intacta. O período documental recente não é somado ao replay histórico.');
para('<b>Principais achados.</b> No histórico anterior a 12/12, Eliteserien tem a maior taxa entre ligas com centenas de observações: 73,92%, 1.986 sinais em 173 jogos. Gols e finalizações ficam perto de 71,8% no agregado. Escanteios acumulam mais erros e a pior taxa agregada. O melhor mercado muda conforme a liga.');
para('Elite histórico: 77,78% em 6.036 sinais, ante 69,50% no convencional. Os subconjuntos diferem em linhas e composição. A comparação não demonstra ganho causal nem autoriza mudança. Turquia, Holanda e Dinamarca têm apenas 7, 7 e 9 jogos históricos elegíveis.');
para('<b>Limites materiais.</b> Snapshot atual sem vintage autenticado, 598 alertas de data, dependência entre sinais e jogos, calendário não homologado e grades diferentes nos estudos recentes. Taxa de acerto não equivale a rentabilidade. Bloqueio de recência mantido.');
page();head('Ranking histórico por campeonato');image('RANKING_VISUAL_LIGAS_IC95.png',400)
page();head('Ranking com amostras e incerteza');table(['Liga','Jogos','Sinais','A / E','Taxa','Wilson95','IC por partida','Cobertura'],[[short.get(r['liga'],r['liga']),r['partidas_avaliadas'],num(r['sinais']),f"{r['acertos']} / {r['erros']}",pct(r['taxa_acerto']),ci(r),ci(r,True),pct(r['cobertura'])] for r in D['leagues']],[115,40,53,78,58,140,140,72]);para('Coorte anterior a 12/12. IC por partida N/D abaixo de 30 jogos. Cobertura entre oportunidades elegíveis. N/D do catálogo por falta de janela não entra na taxa de acerto.');
page();head('O que mais acerta e mais erra em cada liga');table(['Liga','Melhor mercado','Taxa (n)','Pior mercado por taxa','Erros (n)','Melhor período','Pior período'],[[short.get(r['liga'],r['liga']),r['melhor_mercado'],f"{pct(r['melhor_taxa'])} ({r['melhor_n']})",r['pior_mercado'],f"{pct(r['pior_taxa_erro'])} ({r['pior_n']})",f"{r['melhor_periodo']} {pct(r['melhor_periodo_taxa'])}",f"{r['pior_periodo']} {pct(r['pior_periodo_taxa'])}"] for r in D['bestworst']],[95,115,100,125,100,95,95]);para('Pior mercado nesta tabela usa percentual de erros. O ranking por quantidade absoluta está separado, pois mercados com mais sinais podem acumular mais erros. As combinações mais consistentes por limite inferior do IC por partida constam na planilha.');
page();head('Matriz por liga e mercado');image('MAPA_CALOR_MERCADOS.png',395)
page();head('Doze cruzamentos de mercado e período');image('MATRIZ_DESEMPENHO_MAPA_CALOR.png',395)
page();head('Métodos e frequências históricas');
table(['Método','Sinais','A / E','Taxa','Wilson95','IC por partida','Cobertura comum'],[[met,r['sinais'],f"{r['acertos']} / {r['erros']}",pct(r['taxa_acerto']),ci(r),ci(r,True),pct(r['cobertura'])] for met,r in S['cohorts'][H].items()],[145,60,90,65,145,145,85]);
table(['Frequência','Sinais','Acertos','Erros','Taxa','Wilson95','IC por partida'],[[r['frequencia'],r['sinais'],r['acertos'],r['erros'],pct(r['taxa_acerto']),ci(r),ci(r,True)] for r in select(dim='FREQUENCIA') if r['sinais']],[90,65,65,65,90,175,185]);para('Não somar total e Elite: Elite já está incluído no total. Há seleção de linhas diferentes e regressão entre frequência in-sample e resultado seguinte. Não existem sinais Under na regra original reproduzida.');
page();head('Mercados e períodos');image('RANKING_MERCADOS.png',220);image('RANKING_PERIODOS.png',180)
page();head('Histórico versus documental de 12 a 17/12');
recentlg={r['liga']:r for r in select('DOCUMENTAL_12_17')};histlg={r['liga']:r for r in D['leagues']};
table(['Liga','Histórico','n histórico','Recente','n recente','Jogos recentes','Diferença descritiva'],[[short.get(lg,lg),pct(histlg[lg]['taxa_acerto']),histlg[lg]['sinais'],pct(r['taxa_acerto']),r['sinais'],r['partidas_avaliadas'],f"{100*(r['taxa_acerto']-histlg[lg]['taxa_acerto']):+.2f} pp"] for lg,r in recentlg.items()],[140,85,90,85,90,105,140]);para(f'Comparação observacional. Nas mesmas 86 partidas, {different} células mudam de linha/abstenção e {diffreq} de frequência no replay da grade original e base cronologicamente atualizada. Os documentos originais continuam intactos. O recente tem somente duas semanas civis e não permite IC por blocos semanais.');
page();head('Cobertura por competição e temporada');table(['Competição / temporada','Jogos','Elegíveis','Cobertura de datas','Alertas','Derivados'],[[r['competicao'],r['partidas'],r['elegiveis'],r['primeira_data']+' a '+r['ultima_data'],r['alertas_data'],r['derivados']] for r in D['catalog']],[250,55,65,240,65,60]);
page();head('Estabilidade entre temporadas');season=select(dim='TEMPORADA');groups=collections.defaultdict(list)
for r in season:groups[r['liga']].append(r)
table(['Liga','Temporada e desempenho','Leitura'],[[short.get(lg,lg),' | '.join(f"{r['temporada']}: {pct(r['taxa_acerto'])} n={r['sinais']}" for r in rr), 'Amostra curta' if max(r['partidas_avaliadas'] for r in rr)<30 else 'Coortes e elencos diferentes'] for lg,rr in groups.items()],[140,435,160]);para('A planilha e EVOLUCAO_MENSAL_TEMPORADA.csv detalham todos os meses, com n e IC. Uma única temporada ou mês não permite separar efeito de calendário de qualidade do método. Equipes promovidas reiniciam a janela na mesma temporada.');
page();head('Aprendizagens e limites de interpretação');
for text in ['Escanteios: 3.959 erros em 12.844 sinais históricos (30,82%). Mais vulnerável no agregado, mas o mercado de maior taxa de erros varia por liga. Argentina tem gols como maior percentual de erros, enquanto escanteios têm mais erros absolutos.','Finalizações: 71,83% no agregado. Brasileirão tem 75,53% nesse mercado, mas sua taxa de erros mais alta ocorre em chutes no gol. Não reduzir cada liga ao diagnóstico geral.','Período: 2T 72,30%, 1T 70,17%, FT 69,00%. Sinais são dependentes e as linhas são diferentes. O resultado não identifica um período intrinsecamente superior.','Frequência: 7/10 realiza 67,16%, 8/10 72,32%, 9/10 76,28% e 10/10 80,28%. A frequência no histórico selecionado não deve ser lida como probabilidade futura.','Dependência: IC agregado por partida 69,89-71,19%, frente ao Wilson 70,13-70,95%. Bootstrap de 88 semanas 69,87-71,23%. Ainda há dependência entre equipes e amostras móveis.','Qualidade: retirar alvos/amostras com alertas de data mantém 33.802 sinais a 70,64%. Coortes diferentes impedem atribuir efeito causal. O snapshot atual não prova disponibilidade vintage.','Nenhum filtro foi treinado, ajustado ou promovido. Modelos LV4/Elite, Radar, Android, 659 jogos pessoais e produção preservados. Sem merge, deploy ou ROI.']:para(text)
page();head('Reprodução, fontes e continuidade');
para('Núcleo LV4 original e definição Elite documental em commit fixado, controle temporal de data e título, linhas persistidas antes da liquidação e hashes verificáveis. A reprodução passou por 57.300 comparações de decisão com o núcleo TypeScript e 4.775 testes de contaminação pelo alvo/futuro. Adaptadores de leitura/identidade foram necessários; não há homologação ponta a ponta da interface.');
for label,url in [('Base experimental preservada','https://drive.google.com/file/d/1SpY0qx_oILkCFIISNZDjMXRILZzyVzku/view'),('Núcleo LV4 original','https://github.com/azevedosouza22/futstats/blob/6ef66d14/src/radarV4LabToday.ts'),('Definição Elite documental','https://github.com/azevedosouza22/futstats/blob/6ef66d14/research/radar-v4-lab/LV4_ELITE_2026-11-04_TRIAGEM_BRASILEIRAO.json'),('Pasta desta auditoria','https://drive.google.com/drive/folders/1XA85Ao1i4BdudXU7sPuZ3vXvO4w5VkrX'),('HUB PR DRAFT104','https://github.com/azevedosouza22/futstats/pull/104'),('Issue105','https://github.com/azevedosouza22/futstats/issues/105')]:para(f'<link href="{url}" color="#285d9e">{label}</link>')
para('Planilha completa: rankings por liga, mercado, período, método, frequência, temporada e mês; catálogo e auditoria individual. CSV individual mantém todas as 71.592 células, incluindo elegibilidade, motivos e históricos. Relatório de robustez distingue limitações estatísticas de pendências documentais.');
para('Não há pendências estatísticas ocultas nos sinais elegíveis. Permanecem limites de homologação de vintage, calendários, identidades e amostras curtas. Qualquer modificação futura exige análise e autorização do usuário.');
def footer(c,doc):
 c.setFont('DV',8);c.setFillColor(colors.HexColor('#667583'));c.drawString(38,20,'F360  |  Auditoria histórica  |  18/12/2026  |  Somente pesquisa');c.drawRightString(landscape(A4)[0]-38,20,str(doc.page))
SimpleDocTemplate(str(O/'RELATORIO_EXECUTIVO_POR_LIGA.pdf'),pagesize=landscape(A4),leftMargin=38,rightMargin=38,topMargin=34,bottomMargin=36).build(story,onFirstPage=footer,onLaterPages=footer)
print(json.dumps(dict(pdf='gerado',linhas_documentais_diferentes=different,frequencias_diferentes=diffreq)))
