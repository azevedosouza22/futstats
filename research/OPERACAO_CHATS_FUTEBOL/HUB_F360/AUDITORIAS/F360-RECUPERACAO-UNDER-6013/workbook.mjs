import fs from 'node:fs/promises';
import {Workbook,SpreadsheetFile} from '@oai/artifact-tool';
const P='/workspace/scratch/41b66faaf8c7/outputs/f360_recuperacao_under_6013';const d=JSON.parse(await fs.readFile(P+'/workbook_data.json','utf8'));
async function create(name,specs){
 const wb=Workbook.create({defaultFont:'Helvetica Neue'});wb.calculationSettings={mode:'autoNoTable',iterate:true,iterateCount:100,iterateDelta:.001};let ind=0;
 for(const [sn,title,rows,fields] of specs){
 const s=wb.worksheets.add(sn);s.showGridLines=false;s.printLayout={orientation:'landscape',fitToPage:true,fitToWidth:1,fitToHeight:0,margins:{left:.25,right:.25,top:.3,bottom:.3,header:.1,footer:.1}};
 const keys=fields||[...new Set(rows.flatMap(Object.keys))];s.getRange('A:A').format.columnWidth=2.833333333333;s.getRangeByIndexes(0,1,1,keys.length).format.columnWidth=18;s.getRange('B:B').format.columnWidth=30;s.getRange('B2').values=[[title]];s.getRange('B2').format.font={name:'Helvetica Neue',size:14,bold:true,color:'#14344f'};s.getRange('B3').values=[['Pesquisa documental; modelos preservados; pendencias explicitadas']];s.getRange('B3').format.font={name:'Helvetica Neue',size:10,color:'#566474'};
 s.getRangeByIndexes(5,1,1,keys.length).values=[keys];s.getRangeByIndexes(5,1,1,keys.length).format={fill:'#e8eef3',font:{name:'Helvetica Neue',size:10,bold:true,color:'#172631'},wrapText:true,rowHeight:34,horizontalAlignment:'center',verticalAlignment:'center'};
 if(rows.length){s.getRangeByIndexes(6,1,rows.length,keys.length).values=rows.map(r=>keys.map(k=>r[k]??null));s.getRangeByIndexes(6,1,rows.length,keys.length).format={font:{name:'Helvetica Neue',size:10},rowHeight:30,verticalAlignment:'center',wrapText:true};const t=s.tables.add(s.getRangeByIndexes(5,1,rows.length+1,keys.length),true,'F360AuditTable'+ind++);t.style='TableStyleLight1';s.freezePanes.freezeRows(6);}
 const widths=keys.map(k=> /descricao|valor$|regra_justificou|situacao_documental/.test(k)?100:/caminho_url|historicos_ids/.test(k)?65:/decisao_id|fonte$|versao/.test(k)?48:/tema$|medida$|liga$|mandante|visitante|grupo$|populacao|classificacao/.test(k)?32:20);
 for(let ki=0;ki<keys.length;ki++)s.getRangeByIndexes(0,ki+1,1,1).format.columnWidth=widths[ki];
 for(let ri=0;ri<rows.length;ri++){const lines=Math.max(...keys.map((k,ki)=>Math.ceil(String(rows[ri][k]??'').length/(widths[ki]*.92))));s.getRangeByIndexes(ri+6,1,1,keys.length).format.rowHeight=Math.min(180,Math.max(28,lines*14+8));}
 const di=keys.indexOf('data_utc');if(di>=0&&rows.length)s.getRangeByIndexes(6,di+1,rows.length,1).setNumberFormat('yyyy-mm-dd hh:mm');
 for(let ki=0;ki<keys.length;ki++){if(/taxa|cobertura|participacao|ic95|Wilson|ICpartida|diferenca/.test(keys[ki])&&rows.length)s.getRangeByIndexes(6,ki+1,rows.length,1).setNumberFormat('0.00%');}
 if(sn==='Rankings'){
 // First columns fixed below: G acertos, H erros, I taxa; formula caches recalculated.
 for(let i=0;i<rows.length;i++){let n=i+7;s.getRange(`I${n}`).formulas=[[`=IFERROR(G${n}/SUM(G${n}:H${n}),"n.a.")`]];s.getRange(`J${n}`).formulas=[[`=IFERROR((I${n}+3.84145882069412/(2*SUM(G${n}:H${n}))-1.95996398454005*SQRT(I${n}*(1-I${n})/SUM(G${n}:H${n})+3.84145882069412/(4*SUM(G${n}:H${n})^2)))/(1+3.84145882069412/SUM(G${n}:H${n})),"n.a.")`]];s.getRange(`K${n}`).formulas=[[`=IFERROR((I${n}+3.84145882069412/(2*SUM(G${n}:H${n}))+1.95996398454005*SQRT(I${n}*(1-I${n})/SUM(G${n}:H${n})+3.84145882069412/(4*SUM(G${n}:H${n})^2)))/(1+3.84145882069412/SUM(G${n}:H${n})),"n.a.")`]];}
 s.getRange(`I7:M${rows.length+6}`).setNumberFormat('0.00%');s.getRange('B:D').format.columnWidth=34;
 }
 if(sn==='Brighton linhas'){s.getRange('B:B').format.columnWidth=46;s.getRange('I:I').format.columnWidth=42;}
 }
 wb.recalculate();console.log((await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#NUM!',options:{useRegex:true,maxResults:10},maxChars:800})).ndjson);
 for(const spec of specs){const ss=spec[0];try{const pic=await wb.render({sheetName:ss,range:'B2:H12',scale:1,format:'png'});await fs.writeFile(P+'/'+name+'_'+ss.replaceAll(' ','_')+'.png',new Uint8Array(await pic.arrayBuffer()));}catch(e){console.log('Render',ss,e.message);}}
 const f=await SpreadsheetFile.exportXlsx(wb);await f.save(P+'/'+name+'.xlsx');console.log(name,'exportado');
}

const notes=[{tema:'Decisao',descricao:'C: seletor Under LV4/Elite dos 45 sinais nao recuperado. Outros motores Under foram encontrados; nao sao substitutos.'},{tema:'Historico',descricao:'Elegibilidade Under N/D; 0 sinais historicos gerados, taxa N/D. Nao e 0% de acerto.'},{tema:'Documental',descricao:'45 sinais; 13 partidas; uma data; 35 acertos e 10 erros. 24 Elite e 21 convencionais; criterio Elite Under ausente.'},{tema:'Contagens',descricao:'32 frequencias compativeis com janela candidata e 13 divergentes. Os IDs e medias reconstruidos nao sao historicos originais comprovados.'},{tema:'Protecao',descricao:'Base6013 e modelos preservados. Sem implementacao Under substituta, merge ou deploy. Recencia bloqueada.'}];
const summary=Object.entries(d.resumo).filter(([k,v])=>typeof v!=='object').map(([medida,valor])=>({medida,valor}));
const keys45=['decisao_id','id_flashscore','liga','mandante','visitante','mercado','periodo','linha','frequencia','metodo','resultado_observado','resultado','frequencia_recalculada','frequencia_numerica_confere','media_reconstruida','volatilidade_reconstruida','distancia_real_linha','classificacao_reproducao','situacao_documental','historicos_ids_reconstruidos','historicos_ids_originais','regra_justificou_selecao'];
await create('AUDITORIA_BRIGHTON_IPSWICH',[
 ['Conclusao','Brighton: 5 Under errados; seletor original nao recuperado',notes],
 ['Cinco sinais','Linhas publicadas e valores reconstruidos identificados',d.brighton,keys45],
 ['Historicos candidatos','Somente datas anteriores; IDs reconstruidos, nao originais',d.historicos45.filter(r=>JSON.stringify(r).includes('ERRNfIoB'))],
 ['Fontes','Versoes e fontes consultadas; atribuir cada linhagem separadamente',d.inventario,['fonte_id','tipo','titulo','caminho_url','versao','data_fonte','papel']]
]);
await create('AUDITORIA_HISTORICA_UNDER',[
 ['Decisao','Historico Under bloqueado; documental separado',summary],
 ['Documental 45','45 registros conciliados; 0 seletores reproduzidos exatamente',d.under45,keys45],
 ['Ligas bloqueadas','Under historico N/D: sem criterio para determinar elegibilidade',d.bloqueios],
 ['Cronologia','Linhagens legitimas encontradas; sem atribuicao automatica ao LV4',d.cronologia],
 ['Limites','Regras ausentes e condicoes de retomada',notes]
]);
await create('COMPARATIVO_OVER_UNDER',[
 ['Comparacao','Over congelado; Under historico indisponivel',d.comparacao],
 ['Documental','Amostra 20/12: 13 partidas e uma data',d.under45,keys45],
 ['Robustez anterior','Contrastes ja publicados; nao sao nova reproducao Under',d.robustez],
 ['Limites','Populacoes e indisponibilidade metodologica',notes]
]);
