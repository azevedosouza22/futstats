import fs from 'node:fs/promises';
import {Workbook,SpreadsheetFile} from '@oai/artifact-tool';
const P='/workspace/scratch/41b66faaf8c7/outputs/f360_over_under_6013';const d=JSON.parse(await fs.readFile(P+'/workbook_data.json','utf8'));
async function create(name,specs){
 const wb=Workbook.create({defaultFont:'Helvetica Neue'});wb.calculationSettings={mode:'autoNoTable',iterate:true,iterateCount:100,iterateDelta:.001};let ind=0;
 for(const [sn,title,rows,fields] of specs){
 const s=wb.worksheets.add(sn);s.showGridLines=false;s.printLayout={orientation:'landscape',fitToPage:true,fitToWidth:1,fitToHeight:0,margins:{left:.25,right:.25,top:.3,bottom:.3,header:.1,footer:.1}};
 const keys=fields||[...new Set(rows.flatMap(Object.keys))];s.getRange('A:A').format.columnWidth=2.833333333333;s.getRangeByIndexes(0,1,1,keys.length).format.columnWidth=18;s.getRange('B:B').format.columnWidth=30;s.getRange('B2').values=[[title]];s.getRange('B2').format.font={name:'Helvetica Neue',size:14,bold:true,color:'#14344f'};s.getRange('B3').values=[['Pesquisa documental; modelos preservados; pendencias explicitadas']];s.getRange('B3').format.font={name:'Helvetica Neue',size:10,color:'#566474'};
 s.getRangeByIndexes(5,1,1,keys.length).values=[keys];s.getRangeByIndexes(5,1,1,keys.length).format={fill:'#e8eef3',font:{name:'Helvetica Neue',size:10,bold:true,color:'#172631'},wrapText:true,rowHeight:34,horizontalAlignment:'center',verticalAlignment:'center'};
 if(rows.length){s.getRangeByIndexes(6,1,rows.length,keys.length).values=rows.map(r=>keys.map(k=>r[k]??null));s.getRangeByIndexes(6,1,rows.length,keys.length).format={font:{name:'Helvetica Neue',size:10},rowHeight:14,verticalAlignment:'center'};const t=s.tables.add(s.getRangeByIndexes(5,1,rows.length+1,keys.length),true,'F360AuditTable'+ind++);t.style='TableStyleLight1';s.freezePanes.freezeRows(6);}
 for(let ki=0;ki<keys.length;ki++){if(/taxa|cobertura|participacao|ic95|Wilson|ICpartida|diferenca/.test(keys[ki])&&rows.length)s.getRangeByIndexes(6,ki+1,rows.length,1).setNumberFormat('0.00%');}
 if(sn==='Rankings'){
 // First columns fixed below: G acertos, H erros, I taxa; formula caches recalculated.
 for(let i=0;i<rows.length;i++){let n=i+7;s.getRange(`I${n}`).formulas=[[`=IFERROR(G${n}/SUM(G${n}:H${n}),"n.a.")`]];s.getRange(`J${n}`).formulas=[[`=IFERROR((I${n}+3.84145882069412/(2*SUM(G${n}:H${n}))-1.95996398454005*SQRT(I${n}*(1-I${n})/SUM(G${n}:H${n})+3.84145882069412/(4*SUM(G${n}:H${n})^2)))/(1+3.84145882069412/SUM(G${n}:H${n})),"n.a.")`]];s.getRange(`K${n}`).formulas=[[`=IFERROR((I${n}+3.84145882069412/(2*SUM(G${n}:H${n}))+1.95996398454005*SQRT(I${n}*(1-I${n})/SUM(G${n}:H${n})+3.84145882069412/(4*SUM(G${n}:H${n})^2)))/(1+3.84145882069412/SUM(G${n}:H${n})),"n.a.")`]];}
 s.getRange(`I7:M${rows.length+6}`).setNumberFormat('0.00%');s.getRange('B:D').format.columnWidth=34;
 }
 if(sn==='Brighton linhas'){s.getRange('B:B').format.columnWidth=46;s.getRange('I:I').format.columnWidth=42;}
 }
 wb.recalculate();console.log((await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#NUM!',options:{useRegex:true,maxResults:10},maxChars:800})).ndjson);
 const ss=specs[0][0];try{const pic=await wb.render({sheetName:ss,range:'B2:M15',scale:1.4,format:'png'});await fs.writeFile(P+'/'+name+'.png',new Uint8Array(await pic.arrayBuffer()));}catch(e){console.log('Render',e.message);}
 const f=await SpreadsheetFile.exportXlsx(wb);await f.save(P+'/'+name+'.xlsx');console.log(name,'exportado');
}
const rf=['coorte','dimensao','grupo','partidas','sinais','acertos','erros','taxa_acerto','ic95_inf','ic95_sup','ic95_cluster_inf','ic95_cluster_sup','lado','liga','mercado','periodo','linha','frequencia','metodo','temporada','taxa_erro','ABSTER','ND','VOID','cobertura','oportunidades_comuns','participacao_selecao','amostra','status_lado'];
const notes=[{tema:'Pergunta central',descricao:'Nao identificavel historicamente:coreOriginal gera somenteOver. Under noN/D nao significa0%deacerto.'},{tema:'Fonte',descricao:'Base6013SHA93e1832730ce95776057817fe898e5e376415eb9c43871e2159376327e93763b;arquivo original preservado.'},{tema:'Codigo',descricao:'radarV4LabToday.ts6ef66d14;Elite documental4/11;paridade57864celulas,4822invariancias,0divergencias.'},{tema:'Elegibilidade',descricao:'4822jogos elegiveis/1191inelegiveis.5jogos/equipe,mesmaliga-temporada,>=8IDs;somente dias anteriores.'},{tema:'Historico',descricao:'49574sinaisOver;35027acertos14547erros;8290ABSTER;14292NDinelegiveis.'},{tema:'Under documental',descricao:'45sinais20/12,13partidas,35A10E;uma data,sem regra originalUnder deterministica recuperada.'},{tema:'Populacoes',descricao:'Retrospectivo separado de documentos;coortes retrospectivas e temporais sobrepostas nao somar;simulacoes eapostas fora.'},{tema:'Cobertura',descricao:'Sinais/oportunidades elegiveis comuns. ABSTERdocumental semlado nao distribuido. Under semimplementacao temcoberturaND.'},{tema:'Bootstrap',descricao:'10000porpartida seed20261222;categorias devetores identicos:distribuicao multinomial exata;min10jogos,exploratorio<30.'},{tema:'Temporal',descricao:'Plano60/20/20congelado:ate25/04,26/04-12/09,13/09-20/12. Resultados ja publicos:nao holdout prospectivo inedito.'},{tema:'Comparacao',descricao:'H1controla liga/mercado/periodo/linha;H2 adicionafrequencia;>=5sinais/grupo/estrato;pesos iguais entreestratos comuns.'},{tema:'Conclusao',descricao:'Nenhum dos9contrastes predeclarados qBH<0.05. Nao demonstrou superioridade;nao prova equivalencia.'},{tema:'Individual',descricao:'AUDITORIA_INDIVIDUAL_SINAIS.csv contem todas73692oportunidades,com populacao,linha,frequencia,resultado,volatilidade eIDs historicos. ArquivoCSV completo publicado;nao limitado aoXLSX.'},{tema:'Operacional',descricao:'Linha teorica nao implica linha oferecida. Um bilhete26/11O0.5gols1T@1.82documentado separadamente;multipla incompleta;semROIgeral.'},{tema:'Protecao',descricao:'Nenhum modelo,linha,baseoriginal,Radar,Android,producao ou659registros pessoais alterado.Sem merge/deploy/treino/filtros.'}];
const sum=Object.entries(d.resumo).map(([co,r])=>({coorte:co,partidas:r.partidas,sinais:r.sinais,acertos:r.acertos,erros:r.erros,taxa:r.taxa_acerto,Wilson_inf:r.ic95_inf,Wilson_sup:r.ic95_sup,ICpartida_inf:r.ic95_cluster_inf,ICpartida_sup:r.ic95_cluster_sup,ABSTER:r.ABSTER,ND:r.ND}));
await create('AUDITORIA_HISTORICA_OVER_UNDER',[
 ['Resumo','F360 Over/Under:historico nao identifica desempenhoUnder',sum],
 ['Rankings','Rankings completos;ordenacao por limite inferiorWilson',d.rankings,rf],
 ['Ligas','Todos campeonatos,incluindo insuficientes',d.rankings.filter(r=>r.dimensao==='LIGA'),rf],
 ['Mercados periodos','24combinacoes e cruzamentos porliga',d.rankings.filter(r=>['MERCADO_PERIODO','LIGA_MERCADO_PERIODO'].includes(r.dimensao)),rf],
 ['Linhas frequencias','Liga xmercado xperiodo xlinha xfrequenciaOver',d.linhas,rf],
 ['LV4 Elite','Metodos exclusivos,sem dupla contagem',d.rankings.filter(r=>r.dimensao.startsWith('METODO')),rf],
 ['Temporal','Desenvolvimento,validacao eteste temporal',d.temporal,rf],
 ['Robustez','Contrastes ajustados,BH e ICporpartida',d.robustez],
 ['Sensibilidades','Recencia,qualidade eepisodioBrighton;sem filtro',d.sensibilidade],
 ['Contrafactual','Undercomplementar nao e sinal selecionado',d.contrafactual],
 ['Metodologia','Fontes,populacoes,denominadores e limites',notes]
]);
