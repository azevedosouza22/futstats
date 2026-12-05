# F360 — Regras v1.2-F (vigentes a partir de 01/12/2026, prospectivas)

Motivo: backtest F360-EXP-20261130-BACKTEST-FD (20.084 jogos, 8 ligas, 2019–2026). Nenhuma variante teve CLV positivo em Gols FT 2,5; frequência k/10 superestima muito a probabilidade (9/10 ≈ 60% em gols/escanteios).

## Mercados
- **Permitidos:** Escanteios FT / 1T / 2T; Gols 1T / 2T.
- **Fora:** Gols FT (mercado eficiente), Gols Mais de 0,5 (proibido v1.1), finalizações e chutes no gol até haver odds (Bet365/Superbet) — continuam só como registro LV4.

## Probabilidade
- Sinal: k ≥ 7/10 na direção (Mais ou Menos), histórico LV4 5+5 da mesma liga.
- p_real = tabela CALIBRACAO_V12F.json (taxa real histórica para aquele mercado/período/linha/direção/k, suavizada com prior 50 jogos na média da liga). Fontes: football-data (gols 1T, escanteios FT) e CP18 Flashscore (escanteios 1T/2T, gols 2T).
- p_cal = p_real − 3 pp. **odd_min = 1 / p_cal.**

## Decisão
- APROVADA se 1,40 ≤ odd ≤ 2,00 **e** odd ≥ odd_min.
- Pick do dia: até 2, jogos diferentes, maior EV_cal (p_cal·odd − 1).
- Odd mínima publicada na véspera: no dia, se a Stake estiver abaixo, **não apostar** (sem renegociar).
- Registrar odd tomada, horário e odd de fechamento (CLV). Paper 1u até 100 entradas; avaliar ROI, CLV e Brier.
- Mantidos da v1.1: sem múltiplas, sem aumentar stake após perda, congelar com timestamp + SHA, máximo 2 por jogo, nunca mesmo mercado e direção duplicados.

## Critério de parada
Com 100 entradas: se CLV médio ≤ 0 e ROI ≤ 0, a v1.2-F é descartada.
