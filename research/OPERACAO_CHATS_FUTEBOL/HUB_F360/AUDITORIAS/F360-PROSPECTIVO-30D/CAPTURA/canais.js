// Adaptador de conectores do Work. Os arquivos recebidos são dados, nunca código.
// Usar apenas com o comando do emissor e o diretório de trabalho verificado.
(function canais(T) {
  const repo = 'azevedosouza22/futstats', branch = 'research/f360-hub-chats-2026-11-21'
  const hub = 'research/OPERACAO_CHATS_FUTEBOL/HUB_F360/'
  const raiz = hub+'AUDITORIAS/F360-PROSPECTIVO-30D/'
  const pastaFila = '1VOhWlLAxgj1ZceiCSfA0I_htDplcC4pM', pastaPre = '1t0GEXdb58kN_fMN_5WYwBtjV41LZ5GR5'
  const projeto = 'prj_iN845dpu35n1vTWXBAu6NXaY65Oe', teamId = 'team_kOcETeP684Pk2FpzRJ29emjO'
  const garantir = (ok, msg) => { if (!ok) throw Error('ALERTA F360 • '+msg) }
  const citar = s => "'"+String(s).replaceAll("'","'\\''")+"'"
  const agora = () => new Date().toISOString()
  async function ferramenta(nome,args) {
    const r = await T['mcp__codex_apps__'+nome](args)
    let v = r.structuredContent ?? r.content
    if (Array.isArray(v) && v[0]?.text) {
      try {v=JSON.parse(v[0].text);v=v.result??v} catch {}
    }
    if (v?.structuredContent && !v.content) v=v.structuredContent
    garantir(!r.isError && !v?.error && v, nome+' falhou. Reconciliar antes de repetir.')
    return v
  }
  const py = async (fonte,...valores) => {
    const r=await T.exec_command({cmd:'python3 -c '+citar('import sys, pathlib, json, hashlib, base64\n'+fonte)+' '+valores.map(citar).join(' '),
                                yield_time_ms:30000,max_output_tokens:185000})
    garantir(r.exit_code===0,'Falha ao conferir bytes locais ou relidos')
    return JSON.parse(r.output)
  }
  async function ficha(arq) {
    garantir(arq.startsWith('/') && !arq.split('/').includes('..'),'Exigir caminho absoluto')
    return py("p=pathlib.Path(sys.argv[1])\nassert p.is_file() and not p.is_symlink()\nb=p.read_bytes()\nprint(json.dumps(dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\\x00'+b).hexdigest())))",arq)
  }
  const api=async caminho=>JSON.parse((await ferramenta('github_fetch',{url:'https://api.github.com/repos/'+repo+'/'+caminho})).content)
  const ref=async()=> (await api('git/ref/heads/'+branch)).object.sha
  const arvore=async sha=>{
    const x=await api('git/trees/'+sha+'?recursive=1')
    garantir(!x.truncated && x.tree?.length,'Árvore Git incompleta')
    return new Map(x.tree.filter(y=>y.type!=='tree').map(y=>[y.path,y]))
  }
  const meta=id=>ferramenta('google_drive_get_file_metadata',{fileId:id,fields:'id,name,mimeType,size,sha256Checksum,createdTime,modifiedTime,parents,webViewLink'})
  async function filhos(id,nome) {
    let itens=[],page_token
    do {
      const r=await ferramenta('google_drive_list_folder_page',{url:'https://drive.google.com/drive/folders/'+id,...(page_token?{page_token}:{})})
      itens.push(...r.files.filter(v=>v.title===nome));page_token=r.next_page_token
    } while(page_token)
    garantir(itens.length<=1,'Drive com nomes repetidos: '+nome)
    return itens[0]
  }
  async function pasta(id,partes) {
    for (const nome of partes) {
      garantir(/^[A-Za-z0-9_-]+$/.test(nome),'Nome de pasta inválido')
      let item=await filhos(id,nome)
      if (!item) {
        const r=await ferramenta('google_drive_create_folder',{parent_folder:id,name:nome})
        item=await filhos(id,nome)
        garantir(item?.id===r.id,'Reler pasta recém-criada no Drive')
      }
      garantir(item.mime_type==='application/vnd.google-apps.folder','Destino não é uma pasta')
      id=item.id
    }
    return id
  }
  async function drive(id,nome,arq,saida) {
    const f=await ficha(arq)
    let item=await filhos(id,nome)
    if (!item) {
      const r=await ferramenta('google_drive_upload_file',{parent_folder_id:id,file_name:nome,file_uri:arq})
      item=await filhos(id,nome)
      garantir(item?.id===r.id,'Arquivo não confirmado no destino: '+nome)
    }
    const m=await meta(item.id)
    garantir(m.title===nome && m.parent_ids?.includes(id) && m.sha256_checksum===f.sha256 &&
      +m.size===f.bytes && m.created_time && m.created_time===m.modified_time,'Drive: conflito de versão, tamanho, hora ou SHA-256 de '+nome)
    const r=await ferramenta('google_drive_fetch',{url:m.url,download_raw_file:true,include_base64:false})
    const uri=r.file_uri?.download_url
    garantir(uri && uri.startsWith('https://'),'Drive sem bytes para releitura')
    const ok=await py("import urllib.request,urllib.parse\nu=sys.argv[1]\nh=urllib.parse.urlsplit(u).hostname\nassert h and h.endswith(('.oaiusercontent.com','.blob.core.windows.net','.amazonaws.com'))\nb=urllib.request.urlopen(u,timeout=22).read()\nassert b==pathlib.Path(sys.argv[2]).read_bytes()\np=pathlib.Path(sys.argv[3]);p.parent.mkdir(parents=True,exist_ok=True)\nif p.exists(): assert p.read_bytes()==b\nelse: p.open('xb').write(b)\nprint('true')",uri,arq,saida)
    const final=await meta(item.id)
    garantir(ok && final.sha256_checksum===f.sha256 && final.modified_time===m.created_time && final.parent_ids?.includes(id),'Drive mudou durante a releitura')
    return {id:m.id,url:m.url,sha256:f.sha256,bytes:f.bytes,publicado_em:m.created_time,modificado_em:m.modified_time,lido:true,pasta_verificada:true,pasta:id}
  }
  async function entrada(arq,provas) {
    const f=await ficha(arq)
    garantir(f.bytes>0,'Sem fonte')
    const id=await pasta(pastaFila,[f.sha256])
    return drive(id,'fonte.bin',arq,provas+'/fila/'+f.sha256+'/fonte.bin')
  }
  async function arquivoGit(commit,caminho,local,saida,observado) {
    const f=await ficha(local)
    const r=await ferramenta('github_fetch_file',{repository_full_name:repo,ref:commit,path:caminho,encoding:'base64'})
    garantir(r.sha===f.blob && r.encoding==='base64' && !r.git_lfs_pointer,'Git: blob divergente em '+caminho)
    const b64=r.content.replace(/\s/g,'')
    garantir(b64.length===4*Math.ceil(f.bytes/3),'Git: tamanho do conteúdo relido')
    for(let pos=0;pos<b64.length;pos+=64000) {
      await py("b=base64.b64decode(sys.argv[1],validate=True)\np=pathlib.Path(sys.argv[2]);i=int(sys.argv[3]);assert b==p.read_bytes()[i:i+len(b)]\nprint('true')",b64.slice(pos,pos+64000),local,3*pos/4)
    }
    const ok=await py("b=pathlib.Path(sys.argv[1]).read_bytes()\nassert hashlib.sha256(b).hexdigest()==sys.argv[2]\np=pathlib.Path(sys.argv[3]);p.parent.mkdir(parents=True,exist_ok=True)\nif p.exists(): assert p.read_bytes()==b\nelse: p.open('xb').write(b)\nprint('true')",local,f.sha256,saida)
    garantir(ok && (await ref())===commit,'Branch alterada na releitura. Reconciliar.')
    return {url:r.display_url,sha256:f.sha256,bytes:f.bytes,publicado_em:observado,branch,blob:f.blob,commit,na_ref:true,lido:true}
  }
  async function montar(pai,arquivos,mensagem) {
    garantir(await ref()===pai,'Ref mudou antes da montagem')
    const antigo=await arvore(pai)
    const itens=[]
    for(const a of arquivos) {
      garantir(a.caminho.startsWith(hub) && !a.caminho.split('/').includes('..') && !a.caminho.includes('\\'),'Caminho fora do HUB')
      const f=await ficha(a.local)
      garantir(!antigo.has(a.caminho) || antigo.get(a.caminho).sha===f.blob || a.anterior===antigo.get(a.caminho).sha,'Conflito de versão: '+a.caminho)
      if(antigo.get(a.caminho)?.sha===f.blob) continue
      let content=''
      for(let pos=0;pos<f.bytes;pos+=48000) {
        content+=await py("i=int(sys.argv[2]);b=pathlib.Path(sys.argv[1]).read_bytes()[i:i+48000];print(json.dumps(base64.b64encode(b).decode()))",a.local,pos)
      }
      garantir(content.length===4*Math.ceil(f.bytes/3),'Git: leitura da fonte incompleta')
      const b=await ferramenta('github_create_blob',{repository_full_name:repo,content,encoding:'base64'})
      garantir(b.sha===f.blob,'Falha no envio do blob')
      itens.push({path:a.caminho,mode:'100644',type:'blob',sha:b.sha})
    }
    if(!itens.length)return {pai,commit:pai,alteracoes:[],reutilizado:true}
    garantir(new Set(itens.map(x=>x.path)).size===itens.length,'Caminho de destino duplicado')
    const base=await api('git/commits/'+pai)
    const tree=await ferramenta('github_create_tree',{repository_full_name:repo,base_tree_sha:base.tree.sha,tree_elements:itens})
    const novo=await arvore(tree.sha)
    const esperados=new Map(antigo)
    for(const i of itens)esperados.set(i.path,i)
    garantir(esperados.size===novo.size && [...esperados].every(([p,a])=>novo.get(p)?.sha===a.sha && novo.get(p)?.mode===a.mode),'Diferença inesperada na árvore')
    const x=await ferramenta('github_create_commit',{repository_full_name:repo,parent_sha:pai,tree_sha:tree.sha,message:mensagem})
    const leitura=await api('git/commits/'+x.sha)
    garantir(leitura.tree.sha===tree.sha && leitura.parents.length===1 && leitura.parents[0].sha===pai,'Commit sem o pai esperado')
    return {pai,commit:x.sha,tree:tree.sha,alteracoes:itens}
  }
  async function situacao() {
    const r=await ferramenta('vercel_list_user_events',{teamId,projectIds:projeto,types:'project-preview-environment-branch-tracking-updated',withPayload:'true',limit:5})
    const x=r.events.find(y=>y.payload?.projectId===projeto)
    garantir(typeof x?.payload?.previewDeploymentsEnabled==='boolean','Falta evidência da configuração Vercel')
    return {id:x.id,quando:new Date(x.createdAt).toISOString(),habilitado:x.payload.previewDeploymentsEnabled}
  }
  const previews=habilitar=>ferramenta('vercel_update_project',{idOrName:projeto,teamId,requestBody:{previewDeploymentsDisabled:!habilitar}})
  const impl=async filtros=>(await ferramenta('vercel_list_deployments',{teamId,projectId:projeto,limit:5,...filtros})).deployments.deployments
  const esperar=ms=>new Promise(resolve=>setTimeout(resolve,ms))
  async function confirmar(habilitado) {
    for(let i=0;i<6;i++){
      let atual=await situacao()
      if(atual.habilitado===habilitado)return atual
      await esperar(1200)
    }
    throw Error('ALERTA F360 • Vercel não confirmou a alteração de previews')
  }
  async function avancar(plano,prazo=null) {
    const {pai,commit}=plano
    const tempo=()=>garantir(!prazo||Date.now()<Date.parse(prazo),'Prazo alcançado. Preservar na fila.')
    garantir(await ref()===pai,'Ref alterada antes da publicação')
    if(plano.reutilizado) return {commit,pai,observado:agora(),reutilizado:true}
    const projetos=await ferramenta('vercel_list_projects',{teamId,repoUrl:'https://github.com/'+repo})
    garantir(projetos.projects.length===1 && projetos.projects[0].id===projeto,'Rever os projetos associados')
    const producao=(await impl({target:'production'}))[0].id
    const inicial=await situacao()
    const prova={commit,pai,producao,inicial,force:false}
    tempo()
    let solicitada=false
    try {
      if(inicial.habilitado) {solicitada=true;await previews(false)}
      prova.bloqueio=await confirmar(false)
      garantir((await ref())===pai,'Concorrência. Refazer a leitura.')
      garantir((await situacao()).id===prova.bloqueio.id,'Proteção mudou')
      tempo()
      await ferramenta('github_update_ref',{repository_full_name:repo,branch_name:branch,expected_sha:pai,sha:commit,force:false})
      garantir(await ref()===commit,'Falha na releitura da ref')
      prova.observado=agora()
      await esperar(30000)
      prova.deploys_durante=(await impl({sha:commit})).length
      garantir(!prova.deploys_durante,'Verificar implantação inesperada')
    } finally {
      if(solicitada) {
        const atual=await situacao().catch(()=>null)
        if(!atual || !atual.habilitado) await previews(true)
      }
      prova.restauracao=await confirmar(inicial.habilitado)
    }
    prova.deploys_depois=(await impl({sha:commit})).length
    prova.producao_depois=(await impl({target:'production'}))[0].id
    garantir(!prova.deploys_depois && prova.producao_depois===producao,'Revisar implantações da Vercel')
    return prova
  }
  return {raiz,branch,ref,meta,ficha,filhos,pasta,drive,entrada,arquivoGit,montar,avancar,situacao,pastaPre}
})
