# PREJOGO F360v1 / v1.1-F — chat "F360 Análise LV4/Elite"

Registros pré-jogo congelados produzidos no chat de Análise (Claude). Paper trading 1u na odd do snapshot; nenhuma aposta real comprovada. Sem saldo nem dados pessoais.

## Método
- **LV4** (grade do commit 6ef66d14): últimos 5 jogos de cada equipe na mesma liga/temporada, ≥8 IDs; maior linha Over com ≥70%. Elite = ≥9/10 e margem ≥0,8. H123 = recência ≤21 d + ≥3/5 por equipe + margem relativa ≥10%.
- **IND-F360-v1**: p_mkt = de-vig 2 vias; p_ind = (acertos + 20·p_mkt)/(10+20); EV = p_ind·odd − 1. SELECIONAR: EV ≥ 8%, edge ≥ 8 pp, odd ≤ 2,20.
- **v1.1-F** (vigente a partir de 30/11, prospectiva): p_cal = p_ind − 3,0 pp; aposta só se odd 1,40–2,00, p_cal ≥ 58% e EV_cal ≥ 0,05. Proibido Gols Mais de 0,5, odd > 2,00 e múltiplas. Pick do dia ≤ 2, jogos diferentes.
- Bases: CP17 (5.734, SHA 5288c3a2…f928c) e **CP18** (5.879, SHA 077e932f036645f4da4f81ad94328e6c0c4222300d0e9afa4ac39892e8420e4a), ambas no Drive 01_F360_FUTEBOL (não versionadas aqui).
- Odds: Stake via Chrome (29/11) ou prints do usuário (30/11, evidência BRONZE).

## Regras vigentes
- **v1.2-F a partir de 01/12/2026**: ver F360_REGRAS_v1.2-F.md (odd mínima por sinal, calibração empírica, só Escanteios e Gols 1T/2T).

## Registros
| Data | Jogos | Situação | Pick v1.1-F |
|---|---|---|---|
| 29/11 | 27 com odd | v1: 14 APROVADAS (liquidadas no POSJOGO F360-POS-20261129: 6A/8E). Retroteste v1.1-F: 2 | — (v1.1-F não vigente) |
| 30/11 | 7 com odd (Göztepe excluído, já iniciado) | 144 linhas com odd; 0 aprovadas v1.1-F | ABSTER |
| 01/12 | 1 (Coventry × Ipswich, 17:00) | LV4 congelado 30/11 20:53 BRT; odds pendentes | pendente |
| 02/12 | 19 (9 Premier League 17:00 + 10 Brasileirão 21:30) | v1.2-F congelado 01/12 22:59 BRT; base CP18 + suplemento football-data EPL 24–29/11; Brasileirão sem R37 | aguardando odds |

## Arquivos
- `*_CELULAS.csv` / `*_JOGOS.csv`: grade LV4 congelada (campo `congelado_brt`).
- `odds_*.json`: odds brutas Over/Under com `snapshot_brt`.
- `IA_INDEPENDENTE_*`: padrão H360 com p_mkt, p_ind, edge, EV, p_cal, ev_cal, elegivel_v11, pick_do_dia.
- `scripts/`: código usado (python3 -I lv4_dia.py BASE FIXTURES PREFIX; f360v1.py BASE FIXTURES ODDS OUT; f360v11_pick.py OUT 0.03).
- `MANIFESTO_SHA256.txt`: hashes de todos os arquivos.

Liquidação: chat Coleta/Fechamento. Não reprocessar após o início dos jogos.
