# FUTSTATS F360v1 — Fechamento DOCUMENTAL PARCIAL 29/11/2026
**Registro:** F360-POS-20261129-F360V1-PAPER-PARCIAL. Corte: domingo 29/11/2026 (BRT).
**Base das decisões:** [F360v1_29NOV2026_FINAL_27jogos.xlsx](https://docs.google.com/spreadsheets/d/1xfp5y-OXPTWOGVb3Ul1-UtadhFyy3XiG/edit), aba “APOSTAS”, anotada como LV4 congelado 28/11 20:37 BRT e odds coletadas até 22:05 BRT. Não foi encontrado PREJOGO de 29/11 nativamente registrado no PR DRAFT #104. Esta fonte é externa ao HUB, mas está salva no Drive do usuário.

## Situação e escopo
A planilha contém **27 confrontos na agenda**, **440 linhas com odds (14 APROVADA, 50 OBSERVAR, 376 ABSTER)** e 157 sinais LV4/Elite sem odds separados. APROVADA significa **simulação PAPER de 1 unidade**, não aposta Stake executada. Não foram encontrados bilhetes individuais de 29/11. Nenhum modelo foi recalculado.

## APROVADAS (PAPER 1 unidade)
**6 ACERTOS / 8 ERROS em 14 linhas = 42,86%**. Dez jogos envolvidos.
Soma dos retornos fictícios: 10,60 unidades sobre 14 unidades apostadas hipoteticamente; saldo **-3,40 unidades**, ROI paper **-24,29%**. Sem taxas nem arredondamento de book. Esta NÃO é contabilidade financeira de apostas reais.

| Confronto | Linha exata | Odd da fonte | Real | Liquidação |
|---|---|---:|---:|---|
| Auxerre × Marseille | Escanteios FT Menos de 8,5 | 2.19 | 14 | ERRO |
| Brighton × Newcastle | Escanteios 1T Menos de 4,5 | 1.99 | 2 | ACERTO |
| Brighton × Newcastle | Escanteios FT Menos de 10,5 | 1.79 | 8 | ACERTO |
| Crystal Palace × Hull City | Escanteios FT Mais de 10,5 | 2.02 | 10 | ERRO |
| Fulham × Bournemouth | Gols 2T Menos de 1,5 | 1.76 | 1 | ACERTO |
| Fulham × Bournemouth | Gols FT Menos de 2,5 | 2.01 | 3 | ERRO |
| Fulham × Bournemouth | Gols FT Menos de 3,5 | 1.41 | 3 | ACERTO |
| Sunderland × Tottenham | Gols FT Menos de 2,5 | 1.82 | 2 | ACERTO |
| Arsenal × Manchester City | Escanteios FT Mais de 9,5 | 1.80 | 9 | ERRO |
| Hoffenheim × Augsburg | Escanteios 1T Menos de 4,5 | 2.04 | 8 | ERRO |
| Lyon × Monaco | Gols FT Menos de 2,5 | 1.84 | 4 | ERRO |
| Internacional × Red Bull Bragantino | Escanteios 1T Mais de 5,5 | 1.89 | 4 | ERRO |
| Internacional × Red Bull Bragantino | Escanteios FT Mais de 11,5 | 1.83 | 16 | ACERTO |
| Mirassol × Athletico-PR | Escanteios 1T Menos de 4,5 | 1.99 | 5 | ERRO |

## OBSERVAR (não são apostas)
**50 sinais: 19 acertos, 26 erros e 5 N/D** (45 verificáveis, taxa 42,22% apenas entre os liquidados). Não inserir no resultado paper 14. Regras e linhas foram conservadas. Os cinco N/D são estatísticas de escanteios 1ºT sem corroboracão suficientemente sólida:
- Portland Timbers × FC Dallas: Escanteios 1T Menos de 3,5
- Portland Timbers × FC Dallas: Escanteios 1T Menos de 4,5
- Portland Timbers × FC Dallas: Escanteios 1T Menos de 5,5
- Auxerre × Marseille: Escanteios 1T Menos de 4,5
- Coritiba × Flamengo: Escanteios 1T Mais de 4,5

## Problemas de qualidade a verificar
- Resultados vieram de provedores externos, principalmente FootballWebPages, Sky Sports, margus.app, fontes oficiais e notícias. A liquidação ainda precisa ser confrontada diretamente com o Flashscore para se tornar auditoria nativa.
- Uma fonte sobre Portland x Dallas em 29/11 mostrou jogo 0-0/0 cantos, enquanto outros registros apresentam 2-2/10 cantos; por isso três linhas 1T ficaram N/D até inspeção direta.
- Houve confirmação de **8 escanteios no primeiro tempo** de Hoffenheim x Augsburg (Under4.5 perdido), e **5 escanteios no primeiro tempo** de Mirassol x Athletico-PR (Under4.5 perdido).
- Houve **4 escanteios no primeiro tempo** em Internacional x RB Bragantino (Over5.5 perdido) e **16 no jogo completo** (Over11.5 ganho).
- Escanteios e gols de um único jogo produzem múltiplos sinais correlacionados, logo os 14 resultados não são 14 partidas independentes.
- Não se apurou um grupo APROVADO nativo do LV4/Elite, nem apostas realmente executadas. ROI real, acerto Elite separado e ROI H123: N/D.
- Os 376 ABSTER e 157 sem odd são contagens de pré-jogo; não classificar como acertos/erros. Nenhuma alteração nas 5.734 partidas CP17 desta missão.

## Próximos passos para Coleta/Work
Conferir no Flashscore os cinco valores de escanteios 1T N/D: Portland-Dallas (3 sinais), Auxerre-Marseille (1) e Coritiba-Flamengo (1), e comparar as 64 linhas com a fonte padrão. Só então substituir este preliminar por fechamento final sem alterar os critérios pré-jogo. Após confirmar IDs e estatísticas, eventual coleta incremental dos jogos deve seguir procedimento separado.
**Preservar:** PR DRAFT #104, 659 jogos pessoais, CP17, LV4/Elite/H123 experimental, Radar V2/V3/V4, Android e produção; sem merge/deploy.
