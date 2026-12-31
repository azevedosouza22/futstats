"""Entrega documental de matrizes já emitidas. Não seleciona mercados nem gera previsões."""
import argparse
import contextlib
import datetime as dt
import json
import math
import re
import sys
from pathlib import Path
import captura as cap
from captura import p, exigir, ler, objeto, gravar

BASE6023 = '4d0528cd15c5edfade2953cb2a238ca69d9c286209d9c4a80544aa66c5561471'
BASE6036 = '1edb0868bebf2d6acbe185af5bbb4b581c30dcea3f6d933ec80bde0e25db3c89'
PADRAO = cap.RAIZ/'CONTROLE_AGENDA.csv'
PROTECAO = {'PROTOCOLO_PROSPECTIVO.md':'7935a874fca8e473aae0885f07a076ee09f496644dbe775bdcf2a1871aa7cff5',
            'REGISTRO_PREDECLARACAO.json':'c3e2aa35da16d97269ebf692f36a36e5f02077bf917ca0f48c6ca8809dc3b70f',
            'COMPROVANTE_CONGELAMENTO_PROTOCOLO.json':'17449ccca2e168e906b015948cbfc12e02f59adcec39863a896aeb137b502629',
            'prospectivo.py':'8581229091f7ba9c349ad07c2198a32368736af2f5e0a50cb6e1b4d5b63e2958',
            'CAPTURA/captura.py':'2d216c5f26ebcb54022ba559fcd27330913b8fdac751055bd79ee22f21f6dd47'}

@contextlib.contextmanager
def grafia_documental(base):
    # Único processo da CLI. Adaptador temporário de chave composta, sem regravar
    # o CSV, os validadores, o catálogo ou o modelo. O hash cobre os bytes nativos.
    original = p.normalize_league
    def nome(s):
        if s == 'Süper Lig 2026/27':
            return original('Super Lig Turquia 2026/27')
        return original(s)
    alias = p.sha(ler(base)) in (BASE6023, BASE6036)
    try:
        if alias:
            p.normalize_league = nome
        yield alias
    finally:
        p.normalize_league = original

def integridade():
    for nome,sha in PROTECAO.items():
        exigir(p.sha(ler(cap.RAIZ/nome)) == sha, 'Revisar versão do arquivo '+nome)

def validar_base(base,x):
    exigir(x.get('base_sha256')==p.sha(ler(base)), 'Base exata não demonstrada')
    with grafia_documental(base) as alias:
        info=p.validate_base(base,x['base_sha256'])
    exigir(info['rows']==x['base_partidas'] and info['last_date']==x['base_ultima_data'],
           'Tamanho ou corte da base divergente')
    return {'sha256':info['sha256'],'linhas':info['rows'],'colunas':info['columns'],
            'ultima_data':info['last_date'],'alias_documental_6023':alias and p.sha(ler(base)) == BASE6023,
            'alias_documental_aplicado':alias}

def checar(x,bruto,base,agenda,agora):
    exigir(x.get('emissao_integral_conferida') is True and
           x.get('tipo_fonte') in ('ARQUIVO_NATIVO','EXPORTACAO_INTEGRAL_NA_ORIGEM'),
           'Falta a emissão integral na origem. Guardar só na fila.')
    exigir(x.get('fonte_sha256') == p.sha(bruto),'Matriz não vinculada aos bytes recebidos')
    exigir(not x.get('inicio_efetivo'),'Registrar início efetivo em evidência posterior')
    exigir(re.fullmatch('[0-9a-f]{40}',x.get('commit_referencia') or ''),'Ref de arquivo ausente')
    exigir(x.get('origem_previsao') not in (None,'','N/D'),'Origem da emissão ausente')
    prazo=cap.agenda(x,agenda)
    limites=[prazo]
    for k in ('inicio_original','inicio_atual'):
        if x.get(k):
            limites.append(p.timestamp(x[k]))
    exigir(agora < min(limites),'Prazo encerrado. Sem captura retroativa.')
    exigir(not x.get('inicio_original') or prazo<=p.timestamp(x['inicio_original']),
           'Corrigir agenda. Prazo não pode ser prorrogado.')
    exigir(not x.get('inicio_atual') or prazo<=p.timestamp(x['inicio_atual']),
           'Corrigir agenda. Antecipação não refletida.')
    exigir(x['base_ultima_data']<prazo.astimezone(p.BRT).date().isoformat() and
           x['base_ultima_data']<=p.timestamp(x['criado_em']).astimezone(p.BRT).date().isoformat(),
           'Corte da base posterior ou do dia do jogo')
    info=validar_base(base,x)
    by={r['id_fonte']: r['data'] for r in p.readcsv(base)}
    exigir(len(x['celulas'])==12,'Matriz incompleta. Guardar bruto e alertar.')
    for cel in x['celulas']:
        exigir(cel['status_selecao'] in ('SINAL','ABSTER'),'Ausência não é ABSTER')
        exigir(cel.get('status_documental') and cel.get('id_sinal') and cel.get('id_celula'),
               'Identificação documental ausente')
        if not cel.get('versao_metodologica') or not cel.get('commit_modelo'):
            exigir(cel.get('motivo_nd') or x.get('motivo_nd'),'Justificar campos N/D')
        fq=cel.get('frequencia_historica')
        exigir(fq is None or (not isinstance(fq,bool) and 0<=float(fq)<=1),'Frequência inválida')
        for ident in cel.get('historicos_ids') or []:
            exigir(ident in by and by[ident]<prazo.astimezone(p.BRT).date().isoformat(),
                   'ID histórico futuro ou ausente')
        if cel['status_selecao']=='SINAL':
            exigir(cel['lado'] in p.SIDES and cel['metodo'] in p.METHODS,'Conferir lado e classe')
            exigir(not isinstance(cel['linha'],bool) and math.isfinite(float(cel['linha']))
                   and float(cel['linha'])>=0,'Linha inválida')
            exigir(cel['origem_classe'] in ('DOCUMENTAL_NAO_REPRODUZIVEL','MOTOR_REPRODUZIVEL_COMPROVADO'),
                   'Não inferir a origem do sinal')
            if cel['origem_classe']=='MOTOR_REPRODUZIVEL_COMPROVADO':
                exigir(cel.get('commit_modelo') and cel.get('prova_reproducao_url'),
                       'Reprodução não comprovada')
    return info

def preparar(fonte,matriz,base,destino,agenda=PADRAO):
    entrada=cap.receber(fonte,destino)
    integridade()
    bruto=ler(entrada)
    x=objeto(matriz)
    agora=dt.datetime.now(dt.timezone.utc)
    info=checar(x,bruto,base,agenda,agora)
    ident=x['id_partida']
    versao=x['versao_snapshot']
    exigir(re.fullmatch('[a-zA-Z0-9_-]+',ident) and re.fullmatch('v[0-9]{2,}',versao),
           'ID ou versão inválida')
    data=p.timestamp(x['inicio_previsto']).astimezone(p.BRT).strftime('%Y%m%d')
    raiz=destino/'PREJOGO'/data/ident
    n=int(versao[1:])
    anteriores=sorted(int(o.name[1:]) for o in raiz.glob('v*') if o.is_dir())
    exigir(anteriores in (list(range(1,n)),list(range(1,n+1))),
           'Versão fora da sequência. Reconciliar a branch e o Drive.')
    for i in anteriores:
        ant=raiz/f'v{i:02d}'
        if i==n:
            exigir(ler(ant/'matriz.json')==ler(matriz) and ler(ant/'fonte.bin')==bruto,
                   'Conflito de versão')
            continue
        exigir(p.sha(ler(ant/'fonte.bin'))!=p.sha(bruto),'Mesmo original já registrado para este ID')
        anterior=objeto(ant/'matriz.json')
        def ids(payload):
            return {(r['mercado'],r['periodo']):r['id_celula'] for r in payload['celulas']}
        exigir(ids(anterior)==ids(x),'Célula perdeu a identidade')
        exigir(not {z['id_sinal'] for z in anterior['celulas']}&{z['id_sinal'] for z in x['celulas']},
               'ID de sinal reutilizado entre versões')
    pasta=cap.preparar(entrada,matriz,destino,agenda,agora)
    controle=objeto(pasta/'controle.json')
    return dict(controle,base=info,pasta=str(pasta.resolve()),prazo=x['inicio_previsto'],
                id_partida=ident,confronto=x['mandante']+' × '+x['visitante'])

def conferir(pasta,provas,base,agenda=PADRAO,inicio=None):
    integridade()
    x=objeto(pasta/'matriz.json')
    validar_base(base,x)
    exigir(x.get('fonte_sha256')==p.sha(ler(pasta/'fonte.bin')),'Fonte alterada')
    exigir(x.get('emissao_integral_conferida') is True,'Sem cotejo da emissão')
    comprovantes=objeto(provas/'provedores.json')
    for nome in ('matriz.json','fonte.bin'):
        pr=comprovantes[nome]
        exigir(pr['git']['commit']==comprovantes['matriz.json']['git']['commit'],'Commits divergentes')
        exigir(pr['git'].get('branch')=='research/f360-hub-chats-2026-11-21','Branch incorreta')
        exigir(pr['drive'].get('pasta_verificada') is True,'Pasta Drive não confirmada')
    with grafia_documental(base) as alias:
        estado=cap.conferir(pasta,provas,base,agenda,inicio)
    return dict(estado=estado,alias_documental_6023=alias and p.sha(ler(base)) == BASE6023,
                alias_documental_aplicado=alias,admissao_automatica=False,
                recibo_sha256=p.sha(ler(pasta/'recibo.json')))

def executar():
    ap=argparse.ArgumentParser(description=__doc__)
    sub=ap.add_subparsers(dest='modo',required=True)
    for nome,campos in [('preparar','fonte matriz base destino'),('conferir','pasta provas base')]:
        parser=sub.add_parser(nome)
        for campo in campos.split():
            parser.add_argument(campo,type=Path)
        parser.add_argument('--agenda',type=Path,default=PADRAO)
        if nome=='conferir':
            parser.add_argument('--inicio',type=Path)
    args=vars(ap.parse_args())
    try:
        metodo={'preparar':preparar,'conferir':conferir}[args.pop('modo')]
        print(json.dumps(metodo(**args),ensure_ascii=False))
    except (ValueError,KeyError,TypeError,OSError,IndexError,AttributeError) as exc:
        print('ALERTA IMEDIATO. PENDENTE DOCUMENTAL. '+str(exc),file=sys.stderr)
        sys.exit(1)

if __name__=='__main__':
    executar()
