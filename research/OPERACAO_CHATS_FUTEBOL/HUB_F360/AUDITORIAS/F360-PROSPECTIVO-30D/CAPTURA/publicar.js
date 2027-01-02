// Conectores do chat emissor. Manter o diretório de trabalho para retomar falhas.
(async function publicar(T, canal, dados) {
  const {raizLocal,fonte,matriz,base,saida,refLida}=dados
  const cotar = s=>"'"+String(s).replaceAll("'","'\\''")+"'"
  const evidencia={status:'PENDENTE DOCUMENTAL',admissao_automatica:false,etapa:'entrada'}
  const exigir=(ok,m)=>{if(!ok)throw Error(m)}
  const comando=async argv=>{
    const r=await T.exec_command({cmd:argv.map(cotar).join(' '),yield_time_ms:30000,max_output_tokens:4000})
    exigir(r.exit_code===0,r.output.slice(-600)||'Conferência sem resultado')
    return JSON.parse(r.output)
  }
  const salvar=async (arq,obj)=>{
    await comando(['python3','-c',"import pathlib,sys,json\np=pathlib.Path(sys.argv[1]);p.parent.mkdir(parents=True,exist_ok=True)\nb=sys.argv[2].encode()\nif p.exists(): assert json.loads(p.read_bytes())==json.loads(b)\nelse:p.open('xb').write(b)\nprint('true')",arq,JSON.stringify(obj)])
  }
  try {
    exigir(dados.origemConfirmada===true,'Não há fonte integral do processo vigente. Não usar um extrato.')
    exigir([fonte,saida,raizLocal].every(x=>x?.startsWith('/')&&!x.split('/').includes('..')),'Use caminhos absolutos locais')
    evidencia.entrada=await canal.entrada(fonte,saida+'/provas')
    evidencia.etapa='matriz'
    exigir(matriz && base,'Fonte preservada. Falta matriz completa ou base exata.')
    exigir(await canal.ref()===refLida,'Ref alterada. Reconciliar antes de publicar.')
    const anterior=await comando(['python3','-c',[
      "from pathlib import Path",
      "import json,sys,hashlib,re",
      "m=Path(sys.argv[1]).read_bytes();x=json.loads(m);r=Path(sys.argv[2]);f=Path(sys.argv[3]).read_bytes()",
      "mid=x['id_partida'];v=x['versao_snapshot'];assert re.fullmatch(r'[A-Za-z0-9_-]+',mid) and re.fullmatch(r'v[0-9]{2,}',v)",
      "achados=[]",
      "for d in (r/'PREJOGO').glob('????????/'+mid+'/v*'):",
      " if (d/'fonte.bin').is_file() and (d/'fonte.bin').read_bytes()==f:",
      "  assert (d/'matriz.json').read_bytes()==m and d.name==v, 'Reutilizar versão original do mesmo hash'",
      "  if (d/'recibo.json').is_file(): achados.append('/'.join(d.parts[-3:]))",
      "assert len(achados)<=1",
      "print(json.dumps(achados))"].join('\n'),matriz,saida,fonte])
    if(anterior.length) {
      const sid=anterior[0]
      const partes=sid.split('/')
      let d=canal.pastaPre
      for (const nome of partes) {
        d=(await canal.filhos(d,nome))?.id
        exigir(d,'Recibo local sem pasta Drive')
      }
      const relido={}
      for(const nome of ['fonte.bin','matriz.json','controle.json','recibo.json']) {
        exigir(await canal.filhos(d,nome),'Versão anterior incompleta no Drive')
        const local=saida+'/PREJOGO/'+sid+'/'+nome
        const r=saida+'/provas/'+sid+'/revisao/'
        relido[nome]={drive:await canal.drive(d,nome,local,r+'drive/'+nome),
                      git:await canal.arquivoGit(refLida,canal.raiz+'PREJOGO/'+sid+'/'+nome,local,r+'git/'+nome,new Date().toISOString())}
      }
      return {id:sid,status:'RECIBO_EXISTENTE_RELIDO',reutilizado:true,admissao_automatica:false,
              releitura:relido,acao:'Usar a cronologia do recibo já publicado. Não emitir novo alerta de êxito.'}
    }
    const cli=['python3',raizLocal+'/CAPTURA/emissor.py']
    const info=await comando([...cli,'preparar',fonte,matriz,base,saida])
    const sid=info.snapshot_id
    exigir(/^\d{8}\/[A-Za-z0-9_-]+\/v\d{2,}$/.test(sid),'ID ou versão inválida')
    Object.assign(evidencia,{id:sid,jogo:info.confronto,prazo:info.prazo,base:info.base})
    const nomes=['fonte.bin','matriz.json','controle.json']
    const provas=saida+'/provas/'+sid
    const git=canal.raiz+'PREJOGO/'+sid+'/'
    const item=nome=>({caminho:git+nome,local:info.pasta+'/'+nome})
    const pasta=await canal.pasta(canal.pastaPre,sid.split('/'))
    const prova={snapshot_id:sid,conferencia_integral_da_emissao:true}
    const prazo=()=>exigir(Date.now()<Date.parse(info.prazo),'Prazo atingido. Conferir publicações já realizadas.')
    const filaM=await canal.pasta(evidencia.entrada.pasta,sid.split('/'))
    for(const nome of ['matriz.json','controle.json']){
      evidencia.etapa='fila/'+nome
      evidencia['fila_'+nome]=await canal.drive(filaM,nome,item(nome).local,provas+'/fila/'+nome)
    }
    for(const nome of nomes) {
      evidencia.etapa='Drive/'+nome
      prazo()
      prova[nome]={drive:await canal.drive(pasta,nome,item(nome).local,provas+'/drive/'+nome)}
    }
    evidencia.etapa='Git/versão'
    prazo()
    const plano=await canal.montar(refLida,nomes.map(item),'research(f360): arquivar emissão original '+sid)
    const avanco=await canal.avancar(plano,info.prazo)
    evidencia.publicacao=avanco
    for(const nome of nomes) {
      evidencia.etapa='Git/releitura/'+nome
      prova[nome].git=await canal.arquivoGit(avanco.commit,git+nome,item(nome).local,provas+'/git/'+nome,avanco.observado)
    }
    evidencia.etapa='conferência'
    await salvar(provas+'/provedores.json',prova)
    const checagem=await comando([...cli,'conferir',info.pasta,provas,base])
    evidencia.verificacao=checagem
    evidencia.etapa='recibo'
    // O recibo preserva os horários observados e fica em um commit posterior.
    const nome='recibo.json'
    const reciboDrive=await canal.drive(pasta,nome,item(nome).local,provas+'/drive/'+nome)
    const planoRec=await canal.montar(avanco.commit,[item(nome)],'research(f360): comprovar a publicação de '+sid)
    const conf=await canal.avancar(planoRec)
    const reciboGit=await canal.arquivoGit(conf.commit,git+nome,item(nome).local,provas+'/git/'+nome,conf.observado)
    exigir(reciboGit.sha256===reciboDrive.sha256 && reciboGit.sha256===checagem.recibo_sha256,'Falha na verificação do recibo')
    Object.assign(evidencia,{status:checagem.estado,etapa:'conferida',prova,recibo:{git:reciboGit,drive:reciboDrive},publicacao_recibo:conf,
      acao:'Avisar, publicar os índices e anexar evidência independente do início efetivo.'})
    return evidencia
  } catch(e) {
    evidencia.erro=String(e.message).slice(0,650)
    evidencia.acao='Alertar imediatamente, preservar fila e confirmar ref e bytes antes de retomar.'
    throw Error('ALERTA F360 '+JSON.stringify(evidencia))
  }
})
