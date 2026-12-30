#!/usr/bin/env python3
"""Conferência documental de 28/12, cópia isolada do validador do HUB."""
import csv
import json
import re
from datetime import date
from pathlib import Path

HUB = Path(__file__).resolve().parents[2]
NEEDED = ["INICIO_AQUI.md", "ESTADO_ATUAL.json", "INDICE_REGISTROS.csv",
          "ESTRATEGIAS.json", "CONTRATO_DADOS.md", "COMANDOS_CHATS.md",
          "CHECKLIST_IMPLANTACAO.md"]
VALID_TYPES = {"CONTROLE", "PREJOGO", "POSJOGO", "APOSTA_USUARIO",
               "COLETA", "EXPERIMENTO", "APROVACAO"}


# Tipos documentais já presentes no índice do HUB. Nunca autorizam treino.
DOCUMENTARY_TYPES = {
    "SIMULACAO_TARDIA", "AUDITORIA_HISTORICA", "POSJOGO_PARCIAL_DOCUMENTAL",
    "POSJOGO_DOCUMENTAL_CONDICIONADO", "AUDITORIA_RETROSPECTIVA_OVER_UNDER",
    "AUDITORIA_DOCUMENTAL_UNDER", "PROTOCOLO_PROSPECTIVO_CP00",
    "PREPARACAO_PRECOORTE", "ACOMPANHAMENTO_PARCIAL", "COMPLEMENTO_AGENDA",
    "FECHAMENTO_DIARIO", "CONTROLE_DOCUMENTAL",
}


def validate():
    for name in NEEDED:
        if not (HUB / name).is_file():
            raise ValueError("Falta arquivo: " + name)

    state = json.loads((HUB / "ESTADO_ATUAL.json").read_text(encoding="utf-8"))
    strategies = json.loads((HUB / "ESTRATEGIAS.json").read_text(encoding="utf-8"))
    if not state.get("repository") or state.get("ref") != "research/f360-hub-chats-2026-11-21":
        raise ValueError("Ref ou repositorio divergente")
    if state.get("main_modified") is not False:
        raise ValueError("Hub nao deve afirmar mudanca no main")
    if state.get("automatic_chat_sync") is not False:
        raise ValueError("Nao afirmar sincronizacao automatica de chats")
    if state.get("approved_strategy_changes") != len(strategies.get("approved_strategies", [])):
        raise ValueError("Contagem de estrategias aprovadas divergente")
    if strategies.get("automatic_promotion") is not False:
        raise ValueError("Promocao automatica nao autorizada")
    ids = set()
    with (HUB / "INDICE_REGISTROS.csv").open(encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh))
    if not rows:
        raise ValueError("Indice vazio")
    for row in rows:
        if row["registro_id"] in ids:
            raise ValueError("ID duplicado: " + row["registro_id"])
        ids.add(row["registro_id"])
        # Fechamentos conjuntos como 2026-12-13_14 guardam os dias no mesmo mês.
        event = row["data_evento"]
        if row["tipo"] == "POSJOGO" and re.fullmatch(r"\d{4}-\d{2}-\d{2}_\d{2}", event):
            start = date.fromisoformat(event[:10])
            end = date.fromisoformat(event[:8] + event[-2:])
            if end <= start or row["pode_treinar"] != "NAO":
                raise ValueError("Intervalo documental invalido ou com treino")
        else:
            date.fromisoformat(event)
        if row["tipo"] in DOCUMENTARY_TYPES:
            if row["pode_treinar"] != "NAO":
                raise ValueError("Registro documental nao pode autorizar treino")
        elif row["tipo"] not in VALID_TYPES:
            raise ValueError("Tipo invalido " + row["tipo"])
        if row["pode_treinar"] not in ("SIM", "NAO"):
            raise ValueError("Flag de treino inesperada")
    print(f"F360 HUB: OK; {len(rows)} referencias; {len(strategies['approved_strategies'])} estrategias aprovadas; sem escrita.")


if __name__ == "__main__":
    validate()
