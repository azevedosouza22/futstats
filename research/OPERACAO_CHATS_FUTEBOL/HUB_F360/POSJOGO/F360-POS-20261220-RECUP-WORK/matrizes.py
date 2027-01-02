from pathlib import Path
import csv,json
P=Path(__file__).parent
# E = estrela explicitamente recuperada; A = ABSTER. Ordem mercado: gols,finalizacoes,alvo,escanteios; FT/1T/2T.
D=[
('ERRNfIoB','11:00','EU3.5:9 EO0.5:9 EU2.5:9|EO20.5:10 EO8.5:9 EO9.5:10|U10.5:8 EO2.5:9 EU6.5:10|EU11.5:9 A EO2.5:10'),
('4b537eVG','11:00','EO1.5:9 O0.5:8 EU2.5:9|EO20.5:10 EO8.5:10 O9.5:8|EU10.5:9 O2.5:8 U6.5:8|EU11.5:9 A EU6.5:9'),
('8UWzkmFk','11:00','O1.5:7 A EU2.5:9|EO20.5:9 EU15.5:9 EO9.5:10|O6.5:7 O2.5:8 EO2.5:9|O6.5:8 U5.5:8 EO2.5:9'),
('byL7b0nn','13:30','O1.5:7 O0.5:7 EO0.5:9|EO20.5:10 EO8.5:9 EO9.5:10|O6.5:8 O2.5:8 EO2.5:9|EO6.5:10 EO2.5:9 EO2.5:9'),
('zktXZBuS','11:30','O1.5:7 O0.5:7 EO0.5:9|EO20.5:9 EO8.5:10 EO9.5:10|EO6.5:9 EO2.5:9 EO2.5:9|O6.5:8 A O2.5:8'),
('4OMdjXP8','13:30','EO1.5:9 A EO0.5:9|EO20.5:9 EO8.5:9 EO9.5:10|O6.5:7 U5.5:8 EO2.5:9|O6.5:8 A EO2.5:10'),
('ClQ4lBfL','15:30','U3.5:7 A EU2.5:9|O20.5:8 EO8.5:9 EU17.5:9|O6.5:8 O2.5:8 EO2.5:9|EO6.5:9 EO2.5:10 O2.5:7'),
('Gn8JSwdU','10:00','O1.5:8 EO0.5:9 EO0.5:9|EO20.5:10 EO8.5:10 EO9.5:10|EO6.5:9 O2.5:8 EO2.5:9|EO6.5:9 EO2.5:9 EO2.5:10'),
('jagxTnjD','12:15','EU3.5:9 A EU2.5:9|EO20.5:9 O8.5:8 EO9.5:9|EU10.5:9 EU5.5:9 U6.5:8|U11.5:8 A U6.5:8'),
('ALiMWUjl','14:30','O1.5:7 A O0.5:8|EO20.5:9 EU15.5:9 EO9.5:9|EU10.5:9 U5.5:8 EO2.5:9|U11.5:8 A O2.5:7'),
('z963WLd5','14:30','EO1.5:9 A O0.5:8|EO20.5:9 EU15.5:10 O9.5:8|EU10.5:10 EU5.5:10 O2.5:8|U11.5:7 A U6.5:8'),
('GvAmz4ct','17:00','O1.5:8 O0.5:8 O0.5:8|EO20.5:9 EO8.5:10 EO9.5:9|O6.5:8 EO2.5:10 U6.5:8|EO6.5:9 EO2.5:9 O2.5:8'),
('C0pkRULk','08:30','EO1.5:9 EO0.5:9 EO0.5:9|O20.5:8 EO8.5:9 O9.5:8|EO6.5:9 EU5.5:9 EO2.5:10|EO6.5:9 O2.5:7 EO2.5:10'),
('8rYNakSE','11:00','O1.5:8 A O0.5:8|O20.5:7 U15.5:8 EO9.5:9|O6.5:8 U5.5:8 EO2.5:9|O6.5:8 O2.5:8 EO2.5:9'),
('faWVcTdR','11:00','U3.5:8 U1.5:8 O0.5:8|O20.5:8 EO8.5:10 EU17.5:9|U10.5:7 U5.5:8 A|EU11.5:9 A U6.5:8'),
('CKzqmCr9','14:00','EO1.5:9 O0.5:8 U2.5:8|EO20.5:10 EO8.5:10 EO9.5:10|EO6.5:9 O2.5:8 EO2.5:10|EO6.5:9 A EO2.5:9'),
('tIgJWjbS','16:45','EO1.5:9 A EO0.5:10|EO20.5:10 EO8.5:10 EO9.5:10|EO6.5:9 O2.5:8 EO2.5:10|EO6.5:9 EO2.5:10 EO2.5:9')]
rows=[]
for id,hour,code in D:
 m=json.loads((P/'coletas'/f'{id}.json').read_text())
 for market,part in zip(['Gols','Finalizações','Chutes no gol','Escanteios'],code.split('|')):
  for per,c in zip(['FT','1T','2T'],part.split()):
   r=dict(decisao_id=f'F360-20DEC-{id}-{market}-{per}',id_flashscore=id,liga=m['competicao'].rsplit(' 2026/27',1)[0],temporada='2026/27',mandante=m['mandante'],visitante=m['visitante'],data='2026-12-20',hora_original_brt=hour,mercado=market,periodo=per,linha='',direcao='',frequencia='',media_historica='N/D_NAO_RECUPERADA',metodo='NAO_APLICAVEL_ABSTER',texto_recuperado='ABSTER',timestamp_original_referido='2026-12-20T02:00:45Z',situacao_documental='EXTRATOS_CHAT_RECUPERADOS_VIA_CONTEXTO;SEM_EXPORTACAO_NATIVA',base_original='F360 atualizada; versao/hash exatos N/D',metodologia_original='5 jogos por equipe;10registros;legendaElite>=90% LV4>=70%;Over eUnder publicados',codigo_fonte=c)
   if c!='A':
    elite=c.startswith('E');cc=c[1:] if elite else c;line,freq=cc[1:].split(':');r.update(linha=float(line),direcao='Over' if cc[0]=='O' else 'Under',frequencia=int(freq),metodo='ELITE' if elite else 'LV4_CONVENCIONAL',texto_recuperado=('⭐ ' if elite else '')+cc[0]+line.replace('.',',')+' '+str(int(freq)*10)+'%')
   rows.append(r)
with (P/'MATRIZES_ORIGINAIS_RECUPERADAS_20DEZ.csv').open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
assert len(rows)==204 and sum(r['linha']!='' for r in rows)==186
print('Matriz',len(rows),'sinais',sum(r['linha']!='' for r in rows),'Elite',sum(r['metodo']=='ELITE' for r in rows),'ABSTER',sum(r['linha']=='' for r in rows))
(P/'CHECKPOINT_CP01_MATRIZES.json').write_text(json.dumps(dict(status='204CELULAS_RECUPERADAS_POR_EXTRATOS;MEDIAS_E_VERSAO_EXATA_ND',universo=17,mencao19='DOIS_CONFRONTOS_NAO_IDENTIFICADOS_NAO_INVENTADOS',timestamp_referido='2026-12-20T02:00:45Z',exportacao_nativa=False,medias_originais_recuperadas=False),indent=2))
