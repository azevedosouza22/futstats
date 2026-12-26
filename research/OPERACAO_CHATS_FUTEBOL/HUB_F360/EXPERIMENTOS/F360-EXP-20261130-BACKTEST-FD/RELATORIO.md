# F360-EXP-20261130-BACKTEST-FD — LV4 / IND-F360-v1 / v1.1-F contra odds históricas

**Dados:** football-data.co.uk (espelho GitHub Char2mant/futbol-veri-aynasi, commit 4a41243c4a2d7f42552996e452db447e4098efa1). 8 ligas (E0, SP1, I1, D1, F1, P1, T1, N1), temporadas 2019/20 a 2026/27 (até 29/11/2026), 20.084 jogos.
**Odds:** Bet365 pré-jogo (B365>2.5 / <2.5) para entrada; Pinnacle fechamento (PC, fallback AvgC) de-vig para CLV. Só existe odd de Gols FT 2,5 — escanteios/finalizações/1T sem odd (avaliados só por calibração).
**Corte temporal:** cada jogo usa apenas jogos anteriores (sem vazamento). LV4 = últimos 5+5 da mesma liga/temporada (n=10).

## 1. Gols FT 2,5 — resultado financeiro (1u por aposta)
| Estratégia | Apostas | Acerto | Odd média | ROI | IC95% | CLV |
|---|---:|---:|---:|---:|---|---:|
| Sempre Over | 20.035 | 53,7% | 1,84 | −4,6% | [−5,9; −3,2] | −5,2% |
| Sempre Under | 20.035 | 46,3% | 2,12 | −6,4% | [−8,0; −5,1] | −5,1% |
| LV4 ≥7/10 | 6.634 | 55,9% | 1,73 | −5,9% | [−8,0; −4,0] | −4,5% |
| LV4 ≥9/10 | 595 | 59,2% | 1,59 | −7,8% | [−14,0; −1,5] | −4,4% |
| LV4 Elite Over | 408 | 64,0% | 1,54 | −3,0% | [−10,6; +4,3] | −4,4% |
| IND-F360-v1 SELECIONAR | 1.448 | 49,9% | 1,89 | −7,2% | [−11,7; −2,6] | −4,6% |
| **v1.1-F** | 445 | 57,8% | 1,73 | **−0,5%** | [−8,4; +8,3] | −3,7% |
| v1.1-F com melhor odd | 971 | 56,3% | 1,74 | −2,3% | [−7,8; +2,6] | −0,7% |
| Poisson EV≥5% | 9.392 | 51,9% | 1,83 | −6,5% | [−8,4; −4,6] | −4,4% |
| Poisson 50/50 mercado, melhor odd | 8.730 | 53,0% | 1,85 | −2,9% | [−4,9; −1,0] | −1,1% |

v1.1-F por temporada oscila entre −21,6% e +22,0% (amostras de 12–84): ruído, não tendência.

## 2. Calibração das frequências LV4 (taxa real quando o histórico 10 jogos marca k/10)
Ver calibracao_lv4.json. Exemplos: Gols FT 2,5 em 9/10 → 60,9% real (base 53,8%); Escanteios FT 9,5 em 9/10 → 58,6% (base 50,4%); Finalizações FT 24,5 em 9/10 → 70,9% (base 51,0%); Chutes no gol 8,5 em 9/10 → 67,3% (base 51,8%); Gols 1T 0,5 em 9/10 → 73,9% (base 71,7%).

## Conclusões
1. **Nenhuma variante tem vantagem em Gols FT 2,5**: CLV negativo em todas; ROI dentro da margem da casa. v1.1-F foi a menos ruim, mas o IC inclui perdas e o CLV −3,7% indica ausência de edge.
2. **k/10 não é probabilidade.** 9/10 em gols ou escanteios significa ~60%, não 90%. Usar tabela de calibração, nunca a frequência crua.
3. **Gols 1T: sinal praticamente nulo.** Escanteios: sinal fraco (+4 a +8 pp). **Finalizações e chutes no gol: sinal forte (+15 a +20 pp)** — são os únicos candidatos, mas precisam de odds (Bet365/Superbet) para teste financeiro.
4. **Melhor odd (line shopping) melhora ~3–5 pp de ROI e ~3 pp de CLV**: obrigatório.
5. Recomendação: sem dinheiro real; manter paper; priorizar coleta de odds de finalizações/chutes no gol e escanteios.
