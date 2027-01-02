# F360 Auditoria histórica por liga

Execução analítica de18/12/2026. Base5966 preservada. Sem alteração, treinamento, otimização ou promoção de modelos.

## Universo e resultados

| Coorte | Jogos avaliados | Sinais | Acertos | Erros | ABSTER | Taxa | Wilson95 | IC por partida |
|---|---:|---:|---:|---:|---:|---:|---|---|
|RETROSPECTIVO_TOTAL|4775|49062|34630|14432|8238|70,58%|70,18% a 70,99%|69,94% a 71,23%|
|HISTORICO_ATE_11DEZ|4688|48118|33943|14175|8138|70,54%|70,13% a 70,95%|69,89% a 71,19%|
|DOCUMENTAL_12_17|86|919|651|268|113|70,84%|67,82% a 73,68%|65,88% a 75,79%|

O total retrospectivo inclui87 jogos de dezembro. O documental preserva86 jogos e919 sinais originais. O jogo da simulação tardia só tem replay hipotético na retrospectiva; seus12 sinais documentais tardios seguem fora da coorte pré-jogo. Não somar coortes sobrepostas.

5.966 partidas catalogadas;4.775 elegíveis;1.188 sem janela5+5/8IDs; três exclusões (All-Stars e dois LigaEuropa sem temporada).15 famílias de competição,14 com sinais,24 grupos competição-temporada,23 com temporada explicitada. Quatro rótulos de temporada:2025,2025/26,2026,2026/27.34 rótulos originais reconciliados apenas na vista analítica.

## Ranking histórico independente do recorte recente

Até11/12:4.688 jogos,48.118 sinais. A ordem inclui amostras curtas e é exclusivamente descritiva.

|Liga|Jogos|Sinais|Taxa|Wilson95|Melhor mercado|Maior taxa de erros|
|---|---:|---:|---:|---|---|---|
|Eliteserien Noruega|173|1986|73,92%|71,94% a 75,80%|Gols 77,15%|Chutes no gol 30,18%|
|Super Lig Turquia|7|79|73,42%|62,76% a 81,91%|Escanteios 87,50%|Chutes no gol 47,62%|
|Brasileirão Série A|307|3377|72,34%|70,81% a 73,82%|Finalizações 75,53%|Chutes no gol 29,13%|
|MLS|876|9492|72,05%|71,14% a 72,94%|Gols 74,37%|Escanteios 30,45%|
|La Liga espanhola|406|4216|71,18%|69,80% a 72,53%|Gols 74,87%|Escanteios 30,76%|
|Eredivisie Holanda|7|83|71,08%|60,57% a 79,73%|Finalizações 76,19%|Gols 35,00%|
|Premier League inglesa|390|4124|71,02%|69,62% a 72,39%|Finalizações 71,90%|Chutes no gol 29,94%|
|Saudi Pro League|321|3420|70,47%|68,92% a 71,97%|Gols 73,20%|Chutes no gol 31,40%|
|Bundesliga|305|3356|70,17%|68,60% a 71,70%|Gols 71,48%|Escanteios 32,06%|
|Liga Portugal|312|3148|70,17%|68,55% a 71,74%|Finalizações 71,65%|Chutes no gol 31,44%|
|Ligue 1 francesa|314|3230|69,57%|67,96% a 71,13%|Finalizações 72,10%|Escanteios 32,35%|
|Primera División Argentina|861|7532|68,34%|67,28% a 69,38%|Finalizações 70,15%|Gols 32,74%|
|Serie A italiana|400|3979|68,18%|66,72% a 69,61%|Finalizações 69,88%|Escanteios 33,56%|
|Superliga Dinamarca|9|96|67,71%|57,83% a 76,22%|Finalizações 80,00%|Escanteios 47,83%|
|Liga Europa|0|0|N/D|N/D a N/D|N/D|N/D|

Elite histórico anterior a12/12:4.695 acertos/1.341 erros em6.036 sinais,77,78%. Convencional:29.248/12.834 em42.082,69,50%. Métodos disjuntos; Elite é subconjunto do total. A diferença reflete seleções e composições diferentes e não comprova superioridade causal.

Turquia e Holanda têm apenas7 jogos elegíveis e Dinamarca9.598 alertas de data com guarda temporal nativa. Snapshot sem vintage autenticado, calendários não homologados e diferenças de grade/amostra no documental recente. Não declarar superioridade ou rentabilidade. Bloqueio de recência mantido.

## Validação

71.592 células auditadas;49.062 sinais liquidados; zero pendências de resultado entre elegíveis.14.292 células N/D indicam falta de janela/escopo, não estatística ausente.57.300 decisões conferidas com o núcleo TypeScript original, zero divergências e4.775 testes de alvo/mesmo dia/futuro aprovados. A conferência usa adaptadores e não certifica a interface ponta a ponta.

4.245 Wilson conferidos independentemente viaSciPy; IC por partida e bootstrap semanal documentados.1.288.656 células individuais conferidas na planilha.21.333 valores de fórmulas coincidiram após abertura/reexportação emLibreOfficeDev26.8. MicrosoftExcel não testado.

## Publicações no Google Drive

[Pasta completa](https://drive.google.com/drive/folders/1XA85Ao1i4BdudXU7sPuZ3vXvO4w5VkrX)

- [RELATORIO_EXECUTIVO_POR_LIGA.pdf](https://drive.google.com/file/d/1G2c3iAf3IgaOK2YI2YubUfDCnr2Fc2N5/view?usp=drivesdk)
- [RANKING_LIGAS_IC95.csv](https://drive.google.com/file/d/1bOblFcyj5Z5A_HuK6HtVwt1rD0T8MtUB/view?usp=drivesdk)
- [RANKING_LIGA_MERCADO_PERIODO.csv](https://drive.google.com/file/d/1wZAEDFs2ezNCtQ1SpmcFKEXLFkIhHoPN/view?usp=drivesdk)
- [RANKING_LV4_VS_ELITE.csv](https://drive.google.com/file/d/1yad7HW7H_nfZn0hE7p_q1Vo1sWo-FV6-/view?usp=drivesdk)
- [MATRIZ_DESEMPENHO_MAPA_CALOR.png](https://drive.google.com/file/d/1HkTK6blB83nC1qhcD3zqt2Biuqka8oH9/view?usp=drivesdk)
- [RANKING_VISUAL_LIGAS_IC95.png](https://drive.google.com/file/d/10vEswfdHqqej8sUzEzQTrdjtT6K_JhUk/view?usp=drivesdk)
- [AUDITORIA_INDIVIDUAL_HISTORICA.csv](https://drive.google.com/file/d/1PDLP-BwMfKyiC5wyMVG7kBEqp8OQ2ysP/view?usp=drivesdk)
- [RELATORIO_ROBUSTEZ_E_LIMITACOES.md](https://docs.google.com/document/d/1s6eCd7CEMaCbWLutCDu3tGCgLkE6MBpY/edit?usp=drivesdk&ouid=116165943672446633954&rtpof=true&sd=true)
- [METODOLOGIA_REPRODUCAO_TEMPORAL.md](https://docs.google.com/document/d/1WUZQInF09QxexfXcgoMxKo-fMO1kgrcd/edit?usp=drivesdk&ouid=116165943672446633954&rtpof=true&sd=true)
- [RESULTADOS.json](https://drive.google.com/file/d/14q111Vy7MBGPResNd-BcmyJirmxX8oME/view?usp=drivesdk)
- [AUDITORIA_HISTORICA_COMPLETA.xlsx](https://docs.google.com/spreadsheets/d/11KaY0GiXwozmiJlv-Bos1jGv8A20DHId/edit?usp=drivesdk&ouid=116165943672446633954&rtpof=true&sd=true)
- [F360_SUPLEMENTOS_E_REPRODUCAO.zip](https://drive.google.com/file/d/1CnAktsf_D0MEcx3VU4dAeuC1IdJre7On/view?usp=drivesdk)
- [MANIFEST_SHA256.json](https://drive.google.com/file/d/1ETT5YDg6ll76-I46gShHifvQYfnltOfi/view?usp=drivesdk)

Os suplementos contêm catálogo completo, evolução mensal/temporada, ranking de frequência, erros por taxa e por quantidade, recência, contraste de métodos, dados-fonte, previsões retrospectivas congeladas e scripts. A base original temSHA-256 a1791b8c27549a9754cb8c9baf6ff38329e5fa35a529647b6380489968bc417e.

## Preservação

Todas as entregas anteriores e as previsões documentais foram preservadas. Não foram alterados LV4, Elite, linhas, filtros, Radar,659 jogos pessoais, Android ou produção. Sem merge ou deploy. Qualquer alteração futura aguarda análise e autorização do usuário.
