"""Arquivo e conferência local da emissão F360. Sem geração, liquidação ou admissão."""
import argparse, csv, datetime as dt, hashlib, json, re, sys
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
import prospectivo as p

def exigir(ok, erro):
    if not ok:
        raise ValueError(erro)

def ler(arq):
    return Path(arq).read_bytes()

def objeto(arq):
    return json.loads(ler(arq))

def gravar(arq, dados):
    arq.parent.mkdir(exist_ok=True, parents=True)
    try:
        with arq.open('xb') as f:
            f.write(dados)
    except FileExistsError:
        exigir(ler(arq) == dados, 'Conflito de versão. Releia a ref e abra outra versão.')

def receber(fonte, destino):
    bruto = ler(fonte)
    exigir(bruto.strip(), 'Fonte ausente. PENDENTE DOCUMENTAL')
    fila = Path(destino) / 'ENTRADA' / p.sha(bruto) / 'fonte.bin'
    gravar(fila, bruto)
    return fila

def agenda(x, arquivo):
    with open(arquivo, encoding='utf-8-sig', newline='') as f:
        jogos = [j for j in csv.DictReader(f) if j['id_partida'] == x['id_partida']]
    exigir(len(jogos) == 1, 'ID da agenda ausente ou duplicado')
    j = jogos[0]
    exigir(all(x[k] == j[k] for k in ('liga','temporada','mandante','visitante')), 'Jogo divergente')
    exigir(j['fonte_oficial'].startswith('https://'), 'Falta fonte da agenda')
    prazo = p.timestamp(x['inicio_previsto'])
    exigir(prazo == p.timestamp(j['inicio_previsto_brt']), 'Horário divergente da agenda')
    return prazo

def preparar(fonte, matriz, destino, agenda_csv, agora=None):
    entrada = receber(fonte, destino)
    dados, bruto = ler(matriz), ler(entrada)
    x = json.loads(dados)
    esquema = objeto(RAIZ/'ESQUEMA_SNAPSHOTS.json')
    exigir(all(k in x for k in esquema['payload_required']), 'Metadados incompletos')
    ident, v = x['id_partida'], x['versao_snapshot']
    exigir(isinstance(ident,str) and re.fullmatch(r'[A-Za-z0-9_-]+',ident) and ident not in ('ND','N_D'), 'ID inválido')
    exigir(isinstance(v,str) and re.fullmatch(r'v[0-9]{2,}',v) and int(v[1:])>0 and v==f'v{int(v[1:]):02d}', 'Use v01, v02, ...')
    prazo = agenda(x, agenda_csv)
    agora = agora or dt.datetime.now(dt.timezone.utc)
    limite = min(prazo,p.timestamp(x['inicio_efetivo'])) if x.get('inicio_efetivo') else prazo
    exigir(p.timestamp(x['fonte_capturada_em']) <= p.timestamp(x['criado_em']) <= agora < limite, 'Pré-jogo fora de prazo ou data futura')
    if x.get('fonte_emitida_em'):
        exigir(p.timestamp(x['fonte_emitida_em']) <= p.timestamp(x['fonte_capturada_em']), 'Fonte posterior')
    protocolo = objeto(RAIZ/'REGISTRO_PREDECLARACAO.json')
    data = prazo.astimezone(p.BRT).date().isoformat()
    exigir(protocolo['coorte_inicio'] <= data <= protocolo['coorte_fim'], 'Fora da janela')
    exigir(x['recencia_bloqueada'] is True and x['aprovacao_operacional'] is False,'Bloqueio operacional')
    exigir(re.fullmatch('[0-9a-f]{64}',x['base_sha256'] or ''),'Hash da base ausente')
    exigir(len(x['celulas'])==12 and {(c['mercado'],c['periodo']) for c in x['celulas']}==
            {(m,t) for m in p.MARKETS for t in p.PERIODS}, 'Exigir doze células distintas')
    for k in ('id_sinal','id_celula'):
        exigir(len({c[k] for c in x['celulas'] if c.get(k)})==12,'Identificadores ausentes ou repetidos')
    for c in x['celulas']:
        exigir(all(k in c for k in esquema['cell_required']), 'Célula incompleta')
        exigir(c['status_selecao'] in ('ABSTER','SINAL','PENDENTE DOCUMENTAL'), 'Seleção inválida')
        if c['status_selecao']!='SINAL':
            exigir(all(c[k] in (None,'N/D','') for k in ('lado','linha','metodo')), 'Não inferir seleção')
        else:
            exigir(c['lado'] in p.SIDES and c['metodo'] in p.METHODS, 'Seleção inválida')
    pasta = Path(destino)/'PREJOGO'/data.replace('-','')/ident/v
    n = int(v[1:])
    anterior = None
    if n>1:
        ant = pasta.parent/f'v{n-1:02d}'
        anterior = p.sha(ler(ant/'matriz.json'))
        exigir(objeto(ant/'controle.json')['sha256_arquivo']==anterior and
                objeto(ant/'matriz.json')['inicio_previsto']==x['inicio_previsto'],'Revisão sem vínculo ou prazo alterado')
    controle = dict(snapshot_id='/'.join(pasta.parts[-3:]),sha256_arquivo=p.sha(dados),
                    sha256_payload_canonico=p.sha(p.canonical(x)), raw_source_sha256=p.sha(bruto),
                    anterior_sha256=anterior, status='EM_FILA_SEM_ADMISSAO')
    gravar(pasta/'controle.json',p.canonical(controle))
    gravar(pasta/'fonte.bin',bruto)
    gravar(pasta/'matriz.json',dados)
    return pasta

def conferir(pasta, provas, base, agenda_csv, inicio=None):
    # Origem dos arquivos de releitura é responsabilidade do conector autenticado.
    pasta, provas = Path(pasta),Path(provas)
    x = objeto(pasta/'matriz.json')
    prazo = agenda(x,agenda_csv)
    a = objeto(pasta/'controle.json')
    exigir(a['snapshot_id']=='/'.join(pasta.parts[-3:]) and pasta.name==x['versao_snapshot']
            and pasta.parent.name==x['id_partida'],'Versão ou jogo incompatível')
    r = objeto(provas/'provedores.json')
    exigir(r['snapshot_id']==a['snapshot_id'] and r['conferencia_integral_da_emissao'] is True,'Falta cotejar a emissão')
    eventos = {'git':[], 'drive':[]}
    for arq,chave in [('fonte.bin','raw_source_sha256'),('matriz.json','sha256_arquivo')]:
        b = ler(pasta/arq)
        exigir(a[chave]==p.sha(b),'Artefato local alterado')
        for canal in eventos:
            m = r[arq][canal]
            exigir(ler(provas/canal/arq)==b and m['sha256']==p.sha(b),'Bytes ou hash divergentes')
            exigir(m['url'].startswith('https://') and m['lido'] is True, 'Releitura incompleta')
            publicado = p.timestamp(m['publicado_em'])
            exigir(p.timestamp(x['criado_em'])<=publicado<prazo and publicado<=dt.datetime.now(dt.timezone.utc),'Publicação tardia ou inconsistente')
            if canal=='git':
                blob = hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
                exigir(m['blob']==blob and re.fullmatch('[0-9a-f]{40}',m['commit']) and
                        m['url'].startswith('https://github.com/azevedosouza22/futstats/blob/'+m['commit']+'/')
                        and m['url'].endswith('/PREJOGO/'+a['snapshot_id']+'/'+arq)
                        and m['na_ref'] is True, 'Git sem confirmação da ref e do blob')
            else:
                exigir(m['id'] and m['url'].startswith('https://drive.google.com/file/d/'+m['id']+'/')
                        and p.timestamp(m['modificado_em'])==publicado,'Identidade ou versão Drive divergente')
            eventos[canal].append(publicado)
    exigir(r['matriz.json']['drive']['id']!=r['fonte.bin']['drive']['id'], 'IDs de arquivo repetidos')
    git,drive = (r['matriz.json'][k] for k in ('git','drive'))
    recibo = dict(a, git_commit=git['commit'],git_blob_sha=git['blob'],git_url=git['url'],
        drive_id=drive['id'],drive_url=drive['url'],raw_source_url=r['fonte.bin']['git']['url'],
        git_readback_verified=True,drive_readback_verified=True,
        git_published_at=max(eventos['git']).isoformat(), drive_created_at=max(eventos['drive']).isoformat(),
        provas=r)
    protocolo = objeto(RAIZ/'REGISTRO_PREDECLARACAO.json')
    protocolo['publicacao_protocolo_em']=objeto(RAIZ/'COMPROVANTE_CONGELAMENTO_PROTOCOLO.json')['publicacao_protocolo_em']
    info=p.validate_base(base,x['base_sha256'])
    exigir(info['last_date']==x['base_ultima_data'],'Data da base divergente')
    ver=p.validate_snapshot(x,recibo,protocolo,base)
    recibo.update(status='CONFERIDO_AGUARDA_EVIDENCIA_DE_INICIO',admissao_automatica=False,verificador=ver['status'])
    if inicio is None:
        gravar(pasta/'recibo.json',p.canonical(recibo))
        return recibo['status']
    exigir(ler(pasta/'recibo.json')==p.canonical(recibo),'Divergência do recibo prévio')
    inicio=objeto(inicio)
    exigir(inicio['snapshot_id']==a['snapshot_id'] and inicio['fonte'].startswith('https://') and
            inicio['verificado'] is True, 'Sem prova do início')
    efetivo = p.timestamp(inicio['inicio_efetivo'])
    exigir(efetivo<=dt.datetime.now(dt.timezone.utc) and
           (not x.get('inicio_efetivo') or p.timestamp(x['inicio_efetivo'])==efetivo),'Início inconsistente')
    situacao = 'REVISAR_ELEGIBILIDADE'
    if max(max(ev) for ev in eventos.values())>=min(prazo,efetivo):
        situacao = 'SIMULAÇÃO TARDIA'
    elif not protocolo['coorte_inicio']<=efetivo.astimezone(p.BRT).date().isoformat()<=protocolo['coorte_fim']:
        situacao = 'FORA_DA_JANELA'
    elif any(c['status_selecao']=='PENDENTE DOCUMENTAL' for c in x['celulas']):
        situacao = 'PENDENTE DOCUMENTAL'
    evento = dict(arquivo=a['sha256_arquivo'],recibo=p.sha(ler(pasta/'recibo.json')),
                  evidencia=inicio,status=situacao,admissao_automatica=False)
    gravar(pasta/('inicio_'+p.sha(p.canonical(evento))+'.json'),p.canonical(evento))
    return situacao

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    sub=ap.add_subparsers(dest='acao',required=True)
    for ac,campos in [('receber','fonte destino'),('preparar','fonte matriz destino'),('conferir','pasta provas base')]:
        parser=sub.add_parser(ac)
        for k in campos.split():
            parser.add_argument(k,type=Path)
        if ac!='receber':
            parser.add_argument('--agenda',default=RAIZ/'CONTROLE_AGENDA.csv',type=Path)
        if ac=='conferir':
            parser.add_argument('--inicio',type=Path)
    args=vars(ap.parse_args())
    acao=args.pop('acao')
    if 'agenda' in args:
        args['agenda_csv']=args.pop('agenda')
    try:
        print({'receber':receber,'preparar':preparar,'conferir':conferir}[acao](**args))
    except (ValueError, TypeError, KeyError, OSError, IndexError) as e:
        raise SystemExit('Sem admissão. Verifique a pendência documental. '+str(e))
