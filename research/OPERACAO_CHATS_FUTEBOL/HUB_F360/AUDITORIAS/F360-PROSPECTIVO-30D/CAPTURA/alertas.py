"""Transições de captura. Não envia mensagens nem admite sinais por conta própria."""
import argparse
import csv
import datetime as dt
import json
import re
from pathlib import Path
from zoneinfo import ZoneInfo

BRT = ZoneInfo('America/Sao_Paulo')
FALHAS = {'FALHA_FILA', 'FALHA_GIT', 'FALHA_DRIVE', 'FALHA_RELATORIO',
          'FALHA_RELEITURA', 'FALHA_HASH', 'FALHA_VERSAO', 'FALHA_HORARIO',
          'FALHA_FLASHScore', 'FALHA_INICIO', 'MATRIZ_INCOMPLETA',
          'FALHA_BASE', 'FALHA_PROTECAO', 'FALHA_EMISSOR', 'FALHA_AGENDA'}
AUSENTE = 'ORIGINAL_AUSENTE_ATE_120MIN'
VENCIDO = 'PRAZO_ORIGINAL_ULTRAPASSADO'
DUPLA = 'DUPLA_CONFERIDA_AGUARDA_INICIO'

def hora(s):
    d = dt.datetime.fromisoformat(s.replace('Z', '+00:00'))
    if d.tzinfo is None:
        raise ValueError('Horário sem fuso')
    return d.astimezone(BRT)

def avaliar(agenda, anterior, observacoes, agora):
    if agora.tzinfo is None:
        raise ValueError('Relógio sem fuso')
    agora = agora.astimezone(BRT)
    estados = dict(anterior['estados'])
    eventos = []
    vistos = set()
    def evento(chave, estado, jogo, ident, prazo, prova, acao):
        if estados.get(chave) == estado:
            return
        eventos.append(dict(chave=chave, anterior=estados.get(chave), estado=estado,
                            jogo=jogo, id_partida=ident, prazo_brt=prazo,
                            observado_brt=agora.isoformat(), evidencia=prova, acao=acao))
        estados[chave] = estado
    for i in observacoes.get('infra', []):
        canal = i['canal']
        estado = i['estado']
        if estado not in FALHAS | {'NORMALIZADO'} or not i['evidencia']:
            raise ValueError('Falha ou resolução sem evidência')
        if estado != 'NORMALIZADO' or 'INFRA-'+canal in estados:
            evento('INFRA-'+canal, estado, 'Serviço '+canal, 'N/D', 'N/D', i['evidencia'], i['acao'])
    jogos = observacoes.get('jogos', {})
    for row in agenda:
        mid = row['id_partida']
        if mid in ('', 'N/D'):
            if row['situacao_analise'].startswith('PENDENTE') and hora(row['inicio_previsto_brt']) <= agora:
                continue  # os registros legados continuam no controle individual
            raise ValueError('Prazo sem ID. Alertar com equipes, liga e horário.')
        if mid in vistos:
            raise ValueError('ID de agenda duplicado '+mid)
        vistos.add(mid)
        obs = jogos.get(mid, {})
        prazos = [hora(row['inicio_previsto_brt'])]
        for valor in (row.get('inicio_efetivo_brt'),obs.get('inicio_original'),
                      obs.get('inicio_atual'),obs.get('inicio_efetivo')):
            if valor not in ('N/D', None, ''):
                prazos.append(hora(valor))
        prazo = min(prazos)
        chave = 'CAPTURA-'+hora(row['inicio_previsto_brt']).strftime('%Y%m%d')+'-'+mid
        nome = row['mandante']+' × '+row['visitante']
        versao = obs.get('versao')
        estado = obs.get('estado')
        evidencia = obs.get('evidencia') or observacoes.get('evidencia_consulta')
        if not evidencia:
            raise ValueError('Sem prova da consulta a '+mid)
        if versao and not re.fullmatch(r'v[0-9]{2,}', versao):
            raise ValueError('Versão inválida')
        def informar(k, est, acao):
            evento(k, est, nome, mid, prazo.isoformat(), evidencia, acao)
        if estado in FALHAS:
            informar(chave+'/'+(versao or 'ND')+'/'+estado, estado, obs['acao'])
        elif estado in {DUPLA, 'INICIO_CONFERIDO', 'LIQUIDACAO_CONFERIDA'}:
            if not (versao and obs.get('recibo_conferido') is True and obs.get('evidencia')):
                raise ValueError('Sucesso sem recibo verificado')
            if not (hora(obs['ultima_publicacao']) < prazo and hora(obs['ultima_publicacao']) <= agora):
                raise ValueError('Publicação tardia ou futura')
            if estado != DUPLA and not obs.get('inicio_efetivo'):
                raise ValueError('Falta o início efetivo')
            informar(chave+'/'+versao, estado, obs['acao'])
            estados[chave] = 'CAPTURADA'
        elif estado not in {None, 'AUSENTE', 'FILA', 'INACESSIVEL'}:
            raise ValueError('Observação inválida')
        for falha in obs.get('resolvidas', []):
            k = chave+'/'+(versao or 'ND')+'/'+falha
            if falha in FALHAS and estados.get(k)==falha and estado!=falha and obs.get('evidencia'):
                informar(k,'NORMALIZADO','Conferir evidência de correção')
        if estados.get(chave) in {'CAPTURADA', VENCIDO}:
            continue
        if estado == 'INACESSIVEL' or observacoes.get('consulta_completa') is not True:
            continue  # falha de acesso deve ser informada em infra, jamais inferir ausência
        if agora >= prazo:
            informar(chave,VENCIDO,'Preservar pendência. Conferir eventual prova contemporânea.')
        elif prazo-agora <= dt.timedelta(minutes=120):
            if estado in (None,'AUSENTE'):
                informar(chave,AUSENTE,'Executar F360 PUBLICAR LV4 no chat de origem imediatamente.')
            elif estado == 'FILA':
                informar(chave,'FILA_SEM_DUPLA','Concluir publicação e releitura nos dois destinos antes do prazo.')
    if set(jogos)-vistos:
        raise ValueError('Há IDs sem agenda. Alertar e conferir a fonte oficial.')
    if not eventos:
        return {'eventos':[], 'estado':anterior}
    novo = dict(anterior, estados=estados, ultima_observacao_brt=agora.isoformat(),
                notificar_mesmo_estado_novamente=False)
    return {'eventos':eventos,'estado':novo}

if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for f in ('agenda', 'anterior', 'observacoes'):
        parser.add_argument(f,type=Path)
    args=parser.parse_args()
    try:
        with args.agenda.open(encoding='utf-8-sig', newline='') as arq:
            resultado=avaliar(list(csv.DictReader(arq)),json.loads(args.anterior.read_bytes()),
                             json.loads(args.observacoes.read_bytes()),dt.datetime.now(BRT))
        print(json.dumps(resultado, ensure_ascii=False, indent=2))
    except (OSError, KeyError, ValueError, TypeError) as exc:
        raise SystemExit('ALERTA DE CONTROLE. Conferir agenda, fila e evidências agora. '+str(exc))
