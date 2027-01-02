import fs from 'node:fs';
import vm from 'node:vm';
import {stripTypeScriptTypes} from 'node:module';
import path from 'node:path';
const out=path.dirname(new URL(import.meta.url).pathname);
const ts=fs.readFileSync(out+'/fontes/radarV4LabToday.ts','utf8').replace(/^import .*?;\n/gm,'');
const source=stripTypeScriptTypes(ts,{mode:'strip'}).replace(/export /g,'');
const sandbox={stats:(m,s,p)=>m[p][s],researchDateBefore:(m,d)=>m.date<d&&(!m.research.titleDate||m.research.titleDate<d),competitionParts:()=>({season:'Sem temporada'}),NO_SEASON:'Sem temporada',resolveCalendarFixture:(data,f)=>({homeId:f.home,awayId:f.away})};
vm.createContext(sandbox);vm.runInContext(source+'\nthis.analyze=analyzeV4Fixture;',sandbox);
const arr=JSON.parse(fs.readFileSync(out+'/paridade_input.json','utf8'));
const mp={'Gols':'goals','Finalizações':'shots','Chutes no gol':'target','Escanteios':'corners'},pp={'FT':'full','1T':'first','2T':'second'};
let checked=0,mutated=0;
for(const g of arr){
 const data={matches:g.history.map(h=>{
  const m={date:h.date,home:h.home,away:h.away,competition:g.competition,research:{sourceId:h.id,titleDate:/^\d{4}-/.test(h.title)?h.title:undefined}};
  for(const [p,v]of Object.entries(h.values))m[pp[p]]=[Object.fromEntries(Object.entries(v).map(([k,v])=>[mp[k],v])),Object.fromEntries(Object.keys(v).map(k=>[mp[k],0]))];return m;
 })};
 const f={date:g.date,home:g.home,away:g.away,competition:g.competition};
 const r=sandbox.analyze(data,f);if(r.status!=='ready')throw Error(g.id+':not_ready');
 for(const e of g.expected){let v=r.picks.find(x=>x.metric===mp[e.mercado]&&x.period===pp[e.periodo]);for(const [a,b]of [['line','linha'],['overs','ocorrencias'],['observed','observados'],['mean','media']])if(v[a]!==e[b])throw Error(g.id+':'+a+' '+v[a]+' '+e[b]);checked++;}
 // Modificar valores de alvo/mesmo dia/futuro nao deve mudar previsoes.
 const poison={...data.matches[0],date:g.date,research:{sourceId:'POISON_TODAY',titleDate:g.date},full:[{goals:999,shots:999,target:999,corners:999},{goals:999,shots:999,target:999,corners:999}]};
 const mutatedReport=sandbox.analyze({matches:[...data.matches,poison,{...poison,date:'2099-01-01',research:{sourceId:'POISON_FUTURE',titleDate:'2099-01-01'}}]},f);
 if(JSON.stringify(r.picks)!==JSON.stringify(mutatedReport.picks))throw Error('Vazamento '+g.id);mutated++;
}
const result={status:'APROVADO',partidas:arr.length,celulas_paridade:checked,testes_alvo_mesmo_dia_futuro:mutated,core:'corpo original analyzeV4Fixture executado sem mudanca de regras',adaptadores:'stats, researchDateBefore, resolveCalendarFixture apenas sobre IDs previamente normalizados; nao equivale a homologacao end-to-end da UI',divergencias:0};
fs.writeFileSync(out+'/PARIDADE_CORE_TS.json',JSON.stringify(result,null,2));console.log(JSON.stringify(result));
