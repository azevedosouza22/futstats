import fs from 'node:fs/promises';
import {Workbook,SpreadsheetFile} from '@oai/artifact-tool';
const out=process.env.F360_AUDIT_OUTPUT||'/workspace/scratch/41b66faaf8c7/outputs/f360_historica_20261218';
const data=JSON.parse(await fs.readFile(out+'/workbook_data.json','utf8'));
const wb=Workbook.create({defaultFont:'Helvetica Neue'});
wb.calculationSettings={mode:'autoNoTable',iterate:true,iterateCount:100,iterateDelta:.001};
const chunkIndex=process.argv.find(x=>x.startsWith('--chunk='))?.split('=')[1];
const names=chunkIndex!==undefined?['Historico individual']:['Resumo','Melhores e piores','Rankings completos','Catalogo temporadas','Catalogo partidas','Historico individual','Documental recente','Erros e qualidade','Metodologia'];
const sheets={};for(const name of names){const s=wb.worksheets.add(name);s.printLayout={orientation:'landscape',fitToPage:true,fitToWidth:1,fitToHeight:0,margins:{left:.25,right:.25,top:.25,bottom:.25,header:.1,footer:.1}};sheets[name]=s;}
const widths={};
function setup(name,title,last=12){const s=sheets[name];s.showGridLines=false;s.getRangeByIndexes(0,0,1,1).format.columnWidth=2;s.getRangeByIndexes(1,1,1,last).format.borders={bottom:{style:'thin',color:'#8c9eae'}};s.getRange('B2').values=[[title]];s.getRange('B2').format.font={name:'Helvetica Neue',size:14,bold:true,color:'#14344f'};s.getRange('B3').values=[[name]];s.getRange('B3').format.font={name:'Helvetica Neue',size:10,color:'#536475'};s.getRangeByIndexes(0,1,1,last).format.columnWidth=16;widths[name]=last;return s;}
function flat(name,title,headers,rows,{start=6,formulas=null,table=true}={}){
 const s=setup(name,title,headers.length);s.getRangeByIndexes(start-1,1,1,headers.length).values=[headers];
 for(let i=0;i<rows.length;i+=2000){s.getRangeByIndexes(start+i,1,Math.min(2000,rows.length-i),headers.length).values=rows.slice(i,i+2000);}
 const body=s.getRangeByIndexes(start,1,Math.max(rows.length,1),headers.length);body.format.font={name:'Helvetica Neue',size:10};body.format.rowHeight=14;body.format.verticalAlignment='center';body.format.horizontalAlignment='right';s.getRangeByIndexes(start,1,Math.max(rows.length,1),1).format.horizontalAlignment='left';
 const header=s.getRangeByIndexes(start-1,1,1,headers.length);header.format={fill:'#e8eef3',font:{name:'Helvetica Neue',size:10,bold:true,color:'#172631'},wrapText:true,rowHeight:32,horizontalAlignment:'center',verticalAlignment:'center'};
 if(table&&rows.length){const t=s.tables.add(s.getRangeByIndexes(start-1,1,rows.length+1,headers.length),true,'AuditTable'+names.indexOf(name));t.showFilterButton=true;t.style='TableStyleLight9';}
 s.freezePanes.freezeRows(start);s.freezePanes.freezeColumns(2);return s;
}
const fields=['coorte','metodo','dimensao','liga','temporada','mes','mercado','periodo','frequencia','direcao','partidas_avaliadas','sinais','acertos','erros','ABSTER','ND','VOID','oportunidades_elegiveis_comuns','taxa_acerto','taxa_erro','cobertura','ic95_inf','ic95_sup','ic95_cluster_inf','ic95_cluster_sup'];
const headers=['Coorte','Método','Dimensão','Liga','Temporada','Mês','Mercado','Período','Frequência','Direção','Jogos avaliados','Sinais','Acertos','Erros','ABSTER','N/D','VOID','Oportunidades elegíveis comuns','Taxa de acerto','Taxa de erro','Cobertura','Wilson95 inferior','Wilson95 superior','IC partida inferior','IC partida superior'];
if(chunkIndex!==undefined){
 const fspec=['id','data','liga','temporada','mercado','periodo','metodo','linha','frequencia','media','real','resultado','elegivel','motivo','defasagem_pior_equipe','n_hist_alerta_data','target_derivado','historicos'];
 const subset=data.individual.slice(Number(chunkIndex)*12000,(Number(chunkIndex)+1)*12000);
 const sheet=flat('Historico individual','Todas as 71.592 decisões retrospectivas',fspec,subset.map(r=>fspec.map(k=>r[k]??null)),{table:false});
 dates(sheet,2,subset,'data');
 const file=await SpreadsheetFile.exportXlsx(wb);await file.save(`/tmp/f360_hist_workbook/chunk_${chunkIndex}.xlsx`);
 console.log('CHUNK_EXPORTADO',chunkIndex,subset.length);process.exit(0);
}
let rows=data.rankings.map(r=>fields.map(k=>r[k]??(k.startsWith('ic95_cluster')?'n.a.':null)));const rank=flat('Rankings completos','Todos os rankings por coorte e método',headers,rows);
rank.getRange('B:B').format.columnWidth=27;rank.getRange('C:C').format.columnWidth=24;rank.getRange('D:D').format.columnWidth=29;rank.getRange('E:E').format.columnWidth=29;rank.getRange('H:H').format.columnWidth=20;rank.getRange('S:S').format.columnWidth=23;
for(let i=0;i<rows.length;i++){
 let n=i+7;rank.getRange(`M${n}`).formulas=[[`=SUM(N${n}:O${n})+R${n}`]];
 rank.getRange(`T${n}:X${n}`).formulas=[[
  `=IFERROR(N${n}/SUM(N${n}:O${n}),"n.a.")`,
  `=IFERROR(O${n}/SUM(N${n}:O${n}),"n.a.")`,
  `=IFERROR(M${n}/S${n},"n.a.")`,
  `=IFERROR((T${n}+3.84145882069412/(2*SUM(N${n}:O${n}))-1.95996398454005*SQRT(T${n}*(1-T${n})/SUM(N${n}:O${n})+3.84145882069412/(4*SUM(N${n}:O${n})^2)))/(1+3.84145882069412/SUM(N${n}:O${n})),"n.a.")`,
  `=IFERROR((T${n}+3.84145882069412/(2*SUM(N${n}:O${n}))+1.95996398454005*SQRT(T${n}*(1-T${n})/SUM(N${n}:O${n})+3.84145882069412/(4*SUM(N${n}:O${n})^2)))/(1+3.84145882069412/SUM(N${n}:O${n})),"n.a.")`
 ]];
}
rank.getRange(`T7:Z${rows.length+6}`).setNumberFormat('0.00%');rank.getRange(`L7:S${rows.length+6}`).setNumberFormat('#,##0');
console.log('Rankings prontos',rows.length);
const summary=setup('Resumo','F360 Auditoria histórica por liga',13);
summary.getRange('B4:N4').merge();summary.getRange('B4').values=[['Base preservada de 5.966 jogos. Retrospectiva separada dos documentos de 12 a 17/12.']];summary.getRange('B4:N4').format.font={name:'Helvetica Neue',size:10};
summary.getRange('B6:J6').values=[['Coorte','Método','Jogos','Sinais','Acertos','Erros','Taxa','Wilson inf.','Wilson sup.']];summary.getRange('B6:J6').format={fill:'#e8eef3',font:{name:'Helvetica Neue',size:10,bold:true},rowHeight:30,wrapText:true,horizontalAlignment:'center',verticalAlignment:'center'};
const cc=['RETROSPECTIVO_TOTAL','HISTORICO_ATE_11DEZ','DOCUMENTAL_12_17'];let si=7;
for(const co of cc)for(const met of ['TOTAL_INCLUI_ELITE','LV4_CONVENCIONAL','ELITE']){const ix=data.rankings.findIndex(r=>r.coorte===co&&r.metodo===met&&r.dimensao==='GERAL')+7;summary.getRange(`B${si}:J${si}`).formulas=[[`='Rankings completos'!B${ix}`,`='Rankings completos'!C${ix}`,`='Rankings completos'!L${ix}`,`='Rankings completos'!M${ix}`,`='Rankings completos'!N${ix}`,`='Rankings completos'!O${ix}`,`='Rankings completos'!T${ix}`,`='Rankings completos'!W${ix}`,`='Rankings completos'!X${ix}`]];si++;}
summary.getRange('B7:J15').format={font:{name:'Helvetica Neue',size:10},rowHeight:14,verticalAlignment:'center'};summary.getRange('D7:J15').format.horizontalAlignment='right';summary.getRange('H7:J15').setNumberFormat('0.00%');summary.getRange('B:B').format.columnWidth=29;summary.getRange('C:C').format.columnWidth=27;
summary.getRange('B18:N18').merge();summary.getRange('B18').values=[['Ranking por liga anterior a 12/12. Ordem do snapshot. Elite incluído no total.']];summary.getRange('B18').format.font={name:'Helvetica Neue',size:10,bold:true};
summary.getRange('B20:M20').values=[['Liga','Jogos','Sinais','Acertos','Erros','Taxa','Wilson inf.','Wilson sup.','IC partida inf.','IC partida sup.','Cobertura','N/D sem janela/escopo']];summary.getRange('B20:M20').format={fill:'#e8eef3',font:{name:'Helvetica Neue',size:10,bold:true},rowHeight:32,wrapText:true,horizontalAlignment:'center',verticalAlignment:'center'};
for(let i=0;i<data.leagues.length;i++){let r=data.leagues[i],rr=i+21,ix=data.rankings.findIndex(x=>x.coorte===r.coorte&&x.metodo===r.metodo&&x.dimensao==='LIGA'&&x.liga===r.liga)+7;summary.getRange(`B${rr}:M${rr}`).formulas=[['E','L','M','N','O','T','W','X','Y','Z','V','Q'].map(c=>`='Rankings completos'!${c}${ix}`)];}
summary.getRange('B21:M35').format={font:{name:'Helvetica Neue',size:10},rowHeight:16,verticalAlignment:'center'};summary.getRange('C21:M35').format.horizontalAlignment='right';summary.getRange('G21:L35').setNumberFormat('0.00%');summary.getRange('B:B').format.columnWidth=29;
summary.getRange('B38:M39').merge();summary.getRange('B38').values=[['Turquia e Holanda: só 7 jogos históricos elegíveis. Dinamarca: 9. Liga Europa: sem amostra elegível. N/D aqui significa ausência de janela/escopo, não resultado pendente.']];summary.getRange('B38:M39').format={font:{name:'Helvetica Neue',size:10},wrapText:true,rowHeight:20};
summary.getRange('B41:M42').merge();summary.getRange('B41').values=[['Wilson trata sinais como independentes. IC por partida exige ao menos 30 jogos. Milhares de comparações são descritivas. Taxa de acerto não demonstra rentabilidade.']];summary.getRange('B41:M42').format={font:{name:'Helvetica Neue',size:10},wrapText:true,rowHeight:20};
const bwfields=['liga','melhor_mercado','melhor_taxa','melhor_n','pior_mercado','pior_taxa_erro','pior_n','maior_erros_absolutos_mercado','maior_erros_absolutos','melhor_periodo','pior_periodo','consistente','consistente_cluster_inf','consistente_n'];
const bw=flat('Melhores e piores','Diagnóstico por liga anterior a 12/12',bwfields,data.bestworst.map(r=>bwfields.map(k=>r[k]??null)));bw.getRange('B:B').format.columnWidth=29;bw.getRange('C:C').format.columnWidth=22;bw.getRange('F:F').format.columnWidth=22;bw.getRange('I:I').format.columnWidth=22;bw.getRange('M:M').format.columnWidth=27;for(const c of ['D','G','N'])bw.getRange(`${c}7:${c}20`).setNumberFormat('0.00%');
const catFields=['competicao','pais','temporada','partidas','elegiveis','sem_janela','excluidas','primeira_data','ultima_data','dias_desde_ultima','alertas_data','derivados','incompletos','duplicacoes','intervalo_max_entre_jogos_equipe','rotulos_originais'];
const cat=flat('Catalogo temporadas','Inventário de competição e temporada',catFields,data.catalog.map(r=>catFields.map(k=>r[k]??null)));cat.getRange('B:B').format.columnWidth=36;cat.getRange('Q:Q').format.columnWidth=45;
const fixtureFields=['id','data','competicao_original','competicao','liga','temporada','mandante','visitante','elegivel','motivo','hist_mandante','hist_visitante','hist_ids','alerta_data','derivado','defasagem_cadastro'];
const fix=flat('Catalogo partidas','Elegibilidade das 5.966 partidas',fixtureFields,data.fixtures.map(r=>fixtureFields.map(k=>r[k]??null)));fix.getRange('D:G').format.columnWidth=31;fix.getRange('H:I').format.columnWidth=22;fix.getRange('K:K').format.columnWidth=38;
const indfields=['id','data','liga','temporada','mercado','periodo','metodo','linha','frequencia','media','real','resultado','elegivel','motivo','defasagem_pior_equipe','n_hist_alerta_data','target_derivado','historicos'];
const ind=flat('Historico individual','Todas as 71.592 decisões retrospectivas',indfields,[],{table:false});ind.getRange('D:D').format.columnWidth=29;ind.getRange('F:F').format.columnWidth=20;ind.getRange('H:H').format.columnWidth=23;ind.getRange('O:O').format.columnWidth=38;ind.getRange('S:S').format.columnWidth=40;
const docfields=['decisao_id','id','data','liga','temporada','mercado','periodo','metodo','direcao','linha','frequencia','media','real','resultado','classe'];
const doc=flat('Documental recente','Documentos originais de 12 a 17/12',docfields,data.recent.map(r=>docfields.map(k=>r[k]??null)));doc.getRange('B:B').format.columnWidth=44;doc.getRange('E:E').format.columnWidth=29;doc.getRange('P:P').format.columnWidth=47;
const errfields=['liga','mercado','resultado','n','media_historica','media_linha','media_real','desvio_medio','defasagem_media'];
const err=flat('Erros e qualidade','Médias, linhas e valores realizados',errfields,data.diagnostics.map(r=>errfields.map(k=>r[k]??null)));err.getRange('B:B').format.columnWidth=29;err.getRange('C:C').format.columnWidth=21;err.getRange(`F7:J${data.diagnostics.length+6}`).setNumberFormat('0.00');
const meta=setup('Metodologia','Fontes, regras e limites da auditoria',8);
const notes=[
 ['Base fonte','https://drive.google.com/file/d/1SpY0qx_oILkCFIISNZDjMXRILZzyVzku/view'],
 ['Núcleo original','https://github.com/azevedosouza22/futstats/blob/6ef66d14/src/radarV4LabToday.ts'],
 ['Definição Elite','https://github.com/azevedosouza22/futstats/blob/6ef66d14/research/radar-v4-lab/LV4_ELITE_2026-11-04_TRIAGEM_BRASILEIRAO.json'],
 ['Pasta publicada','https://drive.google.com/drive/folders/1XA85Ao1i4BdudXU7sPuZ3vXvO4w5VkrX'],
 ['Histórico','Últimos 5 por equipe, mesma liga-temporada, >=8 IDs distintos. Data e título anteriores ao alvo.'],
 ['Seleção','Maior Over da grade original com frequência >=70%. Sem criação de Under.'],
 ['Elite','10 observações, >=9/10, média menos linha >=0,8 gols /3 finalizações /1,5 alvo /2 escanteios. Camada documental provisória.'],
 ['Congelamento','Arquivo de linhas sem resultados persistido e hash calculado antes da liquidação. Congelamento retrospectivo de 18/12.'],
 ['N/D','14.292 células sem elegibilidade de janela ou escopo. Não há resultado estatístico pendente nos sinais avaliáveis.'],
 ['ABSTER','Somente nos jogos com janela elegível sem linha >=70%. Não confundir com falta de janela.'],
 ['Coortes','Retrospectivo total inclui replay recente. Histórico até11/12 e documental12-17 são separados. Não somar as coortes sobrepostas.'],
 ['Cobertura','Sinais sobre oportunidades elegíveis comuns. Elite e convencional usam o mesmo denominador.'],
 ['IC95','Wilson por sinal; sandwich t por partida se >=30 jogos. Bootstrap semanal e contrastes exploratórios nos CSV publicados.'],
 ['Fontes temporais','598 alertas de data. Snapshot atual sem comprovação vintage de disponibilidade histórica.'],
 ['Comparações','Elite usa subconjuntos de mercados e linhas diferentes. Rankings não são testes de superioridade.'],
 ['Recência','Bloqueio mantido. Estratos descritivos não promovem filtros.'],
 ['Reprodução','Contagens e cluster calculados no script analisar.py. Proporções, cobertura e Wilson recalculáveis em Rankings completos. Ranking é ordenação do snapshot.'],
 ['Preservação','Nenhum treino, otimização, alteração de modelo, base, Radar, Android ou produção. Sem merge, deploy ou ROI.'],
 ];
for(let i=0;i<notes.length;i++){let n=6+i*2;meta.getRange(`B${n}`).values=[[notes[i][0]]];meta.getRange(`C${n}:I${n+1}`).merge();meta.getRange(`C${n}`).values=[[notes[i][1]]];meta.getRange(`B${n}:I${n+1}`).format={font:{name:'Helvetica Neue',size:10},wrapText:true,verticalAlignment:'center',rowHeight:17};meta.getRange(`B${n}`).format.font.bold=true;}
meta.getRange('B:B').format.columnWidth=24;
// Datas sao valores Excel numericos, preservando ordenacao.
function dates(sheet,col,records,key,start=7){const vals=records.map(r=>[r[key]?Date.parse(r[key]+'T00:00:00Z')/86400000+25569:null]);sheet.getRangeByIndexes(start-1,col,vals.length,1).values=vals;sheet.getRangeByIndexes(start-1,col,vals.length,1).setNumberFormat('dd/mm/yyyy');}
dates(cat,8,data.catalog,'primeira_data');dates(cat,9,data.catalog,'ultima_data');dates(fix,2,data.fixtures,'data');dates(doc,3,data.recent,'data');
wb.recalculate();
console.log((await wb.inspect({kind:'region',sheetId:'Resumo',range:'B6:J15',maxChars:2200,tableMaxRows:10,tableMaxCols:9})).ndjson);
// Verificar recalculo de taxa a partir de uma contagem editavel, e restaurar.
let first=data.rankings.findIndex(r=>r.coorte==='RETROSPECTIVO_TOTAL'&&r.metodo==='TOTAL_INCLUI_ELITE'&&r.dimensao==='GERAL')+7;
const save=rank.getRange(`N${first}`).values[0][0];rank.getRange(`N${first}`).values=[[0]];wb.recalculate();if(rank.getRange(`T${first}`).values[0][0]!==0)throw Error('Recalculo taxa0 falhou');rank.getRange(`N${first}`).values=[[save]];wb.recalculate();
if(Math.abs(rank.getRange(`T${first}`).values[0][0]-data.summary.cohorts.RETROSPECTIVO_TOTAL.TOTAL_INCLUI_ELITE.taxa_acerto)>1e-12)throw Error('Restauracao falhou');
const errors=await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:20},maxChars:2000});console.log(errors.ndjson);
for(const name of names){const im=await wb.render({sheetName:name,range:name==='Resumo'?'B2:J15':name==='Metodologia'?'B2:I14':'B2:J11',scale:1.2,format:'png'});await fs.writeFile(out+'/preview_'+names.indexOf(name)+'.png',new Uint8Array(await im.arrayBuffer()));}
const file=await SpreadsheetFile.exportXlsx(wb);await file.save('/tmp/f360_hist_workbook/main.xlsx');
await fs.writeFile(out+'/WORKBOOK_VALIDACAO.json',JSON.stringify({sheets:names,rankings:data.rankings.length,decisoes:data.individual.length,documentais:data.recent.length,recalculo_testado:true,restaurado:true},null,2));console.log('EXPORTADO');
