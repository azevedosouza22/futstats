from pathlib import Path
import json
P=Path(__file__).parent
# Copia fiel das leituras visuais FT/1T/2T; ordem gols, finalizacoes, alvo, escanteios.
lotes={
'ERRNfIoB':['Brighton','Ipswich','Premier League inglesa 2026/27',[[4,0],[26,6],[9,4],[12,1]],[[1,0],[15,2],[4,1],[6,0]],[[3,0],[11,4],[5,3],[6,1]],'brighton-2XrRecc3/ipswich-thqhB2MB','2026-12-21T23:30:08.718Z'],
'4b537eVG':['Nottingham','Everton','Premier League inglesa 2026/27',[[2,1],[18,8],[5,3],[4,3]],[[1,0],[14,2],[3,0],[3,1]],[[1,1],[4,6],[2,3],[1,2]],'everton-KluSTr9s/nottingham-UsushcZr','2026-12-21T23:30:22.634Z'],
'8UWzkmFk':['Sunderland','Crystal Palace','Premier League inglesa 2026/27',[[2,2],[16,7],[5,4],[7,2]],[[0,2],[3,6],[0,4],[0,1]],[[2,0],[13,1],[5,0],[7,1]],'crystal-palace-AovF1Mia/sunderland-WSzc94ws','2026-12-21T23:30:28.492Z'],
'byL7b0nn':['Arsenal','Manchester Utd','Premier League inglesa 2026/27',[[3,2],[11,16],[6,6],[4,6]],[[2,1],[9,7],[5,3],[2,1]],[[1,1],[2,9],[1,3],[2,5]],'arsenal-hA1Zm19f/manchester-utd-ppjDR086','2026-12-21T23:30:34.290Z'],
'zktXZBuS':['Freiburg','Stuttgart','Bundesliga 2026/27',[[2,1],[20,14],[8,5],[5,9]],[[1,0],[12,5],[3,1],[3,3]],[[1,1],[8,9],[5,4],[2,6]],'freiburg-fiEQZ7C7/stuttgart-nJQmYp1B','2026-12-21T23:30:40.199Z']}
def salvar(lotes):
 for id,x in lotes.items():
  r=dict(id=id,data='2026-12-20',mandante=x[0],visitante=x[1],competicao=x[2],status='ENCERRADO',url='https://www.flashscore.com.br/jogo/futebol/'+x[6]+'/?mid='+id,consulta_utc=x[7],derivados=[],fonte='Flashscore; leitura direta FT90/1T/2T; gols cabecalhos sumario')
  for per,vs in zip(['FT','1T','2T'],x[3:6]):r[per]=dict(zip(['gols','finalizacoes','alvo','escanteios'],vs))
  for k in ['gols','finalizacoes','alvo','escanteios']:
   for t in range(2):assert r['FT'][k][t]==r['1T'][k][t]+r['2T'][k][t]
  (P/'coletas'/f'{id}.json').write_text(json.dumps(r,ensure_ascii=False))
 if lotes:(P/'CHECKPOINT_CP02_ESTATS.json').write_text(json.dumps(dict(jogos=len(list((P/'coletas').glob('*.json'))),valores=24*len(list((P/'coletas').glob('*.json'))),status='LOTE_SALVO',modelos_alterados=False),indent=2))
if __name__=='__main__':salvar(lotes)
