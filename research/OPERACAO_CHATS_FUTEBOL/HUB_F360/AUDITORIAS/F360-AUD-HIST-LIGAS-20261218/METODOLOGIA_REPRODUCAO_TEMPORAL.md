# Metodologia de reprodução temporal

Auditoria de 18/12/2026. Protocolo PROTOCOLO.json persistido antes da execução, com hash registrado no checkpoint. A base fonte de 5.966 partidas e 55 colunas permanece byte a byte preservada. SHA-256: a1791b8c27549a9754cb8c9baf6ff38329e5fa35a529647b6380489968bc417e.

## Fontes e versões

- LV4: commit 6ef66d14, src/radarV4LabToday.ts, função analyzeV4Fixture.
- Controle temporal: mesmo commit, src/model.ts, researchDateBefore. Uma observação entra somente se data cadastrada e data do título são anteriores à data-alvo. Não foi usada a exceção de revisão oficial de data porque seu objeto autenticado não está no CSV.
- Elite: definição documental original em research/radar-v4-lab/LV4_ELITE_2026-11-04_TRIAGEM_BRASILEIRAO.json. É uma camada provisória documental, não um motor de produção homologado.
- Comparação recente: auditoria documental consolidada 12-17/12, recuperada sem alterar decisões, classes ou resultados. Simulação tardia excluída dessa coorte.

## Regras preservadas

Cinco partidas anteriores por equipe, mesma competição e temporada. União por ID, no mínimo oito IDs distintos e oito observações numéricas. Ordenação ascendente por data e ID. Todos os jogos do mesmo dia ficam fora da amostra. A seleção usa o maior Over da grade original com pelo menos 70% de ocorrências. Média arredondada para uma casa, como o núcleo original. Não há Under nessa regra, e nenhum foi criado.

Grade FT: gols 1,5/2,5/3,5; finalizações 20,5/22,5/24,5/26,5; alvo 5,5/6,5/7,5/8,5; escanteios 6,5/7,5/8,5/9,5.
Grade 1T: gols 0,5/1,5/2,5; finalizações 8,5/10,5/12,5; alvo 2,5/3,5/4,5; escanteios 2,5/3,5/4,5/5,5.
Grade 2T: gols 0,5/1,5/2,5; finalizações 9,5/11,5/13,5; alvo 2,5/3,5/4,5; escanteios 2,5/3,5/4,5/5,5.

Elite: linha já aprovada pelo LV4, exatamente dez observações, nove ou dez excedências e média menos linha >=0,8 gols, >=3 finalizações, >=1,5 alvo ou >=2 escanteios. A classificação Elite é subconjunto do total e excluída do convencional. A comparação não altera a linha escolhida. Margens interpretadas em aritmética decimal, sem falsos negativos de ponto flutuante.

## Identidade e qualidade

Abreviações de liga dos checkpoints foram reconciliadas apenas em uma vista analítica conforme mapeamentos documentados no HUB. Nomes de equipe usam a normalização nativa de acentos e separadores e a variante já documentada Red Bull Bragantino/RB Bragantino. Não houve correspondência aproximada ou mistura de temporadas. MAPEAMENTO_COMPETICOES.csv e CATALOGO_PARTIDAS.csv preservam rótulos originais.

All-Stars MLS excluído da competição. Dois jogos da Liga Europa sem temporada documentada e sem janela não são avaliáveis. FT90 já documentado como derivado permanece identificado, sem ser transformado em leitura direta. Prorrogação não é adicionada a FT90. Dados completos e somas coerentes não certificam identidade, data oficial, qualidade original de todos os fornecedores ou calendário completo.

## Congelamento e verificações

Fase 1 escreve PREVISOES_RETROSPECTIVAS_CONGELADAS.csv sem resultado, calcula SHA-256 e salva checkpoint. Fase 2 une os resultados e liquida as linhas fixadas. O corpo original TypeScript é executado em paralelo de conferência sobre as mesmas amostras normalizadas: 57.300 decisões comparadas, zero diferenças. Testes com alvo/mesmo dia/futuro artificiais passam nas 4.775 partidas. Adaptadores de identidade e stats foram usados, portanto isso não é homologação ponta a ponta da interface nativa. O arquivo congelado é retrospectivo, produzido em 18/12, e nunca é apresentado como registro pré-jogo real.

## Coortes e denominadores

RETROSPECTIVO_TOTAL: maior universo elegível das 5.966 partidas, até 17/12. HISTORICO_ATE_11DEZ: partição anterior ao período documental recente, usada no gráfico principal e nos mapas. REPLAY_12_17: retrospectiva com a grade original e histórico progressivamente disponível pelo critério de data. DOCUMENTAL_12_17: 86 partidas e 919 sinais originais, 651 acertos e 268 erros, preservados e separados. Os grupos se sobrepõem em jogos e não podem ser somados. A base contém 87 jogos reais no período recente, incluindo o jogo da simulação tardia; seu replay hipotético continua exclusivamente retrospectivo.

Taxa = acertos/(acertos+erros). VOID fora dessa fração. Cobertura = sinais/oportunidades elegíveis comuns, inclusive para Elite e convencional. ABSTER é a decisão de não emitir uma linha entre jogos elegíveis. N/D por falta de janela/escopo é explicitamente identificado em motivo, não representa estatística de resultado ainda pendente. A classificação de método de uma abstenção não implica que exista um sinal Elite recusado. Taxas sobre subgrupos internos também constam, sem substituir a cobertura comum.

## Incerteza e dependência

Wilson95 usa z=1,95996398454, sem correção de continuidade. IC ajustado: variância sandwich da proporção agregada, por partida, G/(G-1) * soma_g(A_g-p*N_g)^2/N^2, com quantil t de G-1 graus. Publicado para G>=30 partidas. Por baixo desse limite, N/D. Não é intervalo simultâneo nem elimina dependência entre jogos que compartilham equipes/históricos.

Sensibilidade adicional por blocos de semana civil: bootstrap percentil, 4.000 réplicas, seed 18122026 e mínimo de 20 semanas. Os contrastes Elite-convencional usam influência conjunta por partida, incluindo covariância entre grupos, e ajuste Benjamini-Hochberg apenas na família de contrastes por liga elegíveis. Rankings das muitas células são descritivos, sem teste confirmatório de superioridade. As cores não são um filtro: cinza quando <30 sinais ou <10 partidas; verde >=80%, amarelo >=60% e <80%, vermelho <60%.

## Reprodução

Executar analisar.py, paridade.mjs e relatorios.py com a base e a auditoria documental indicadas. workbook.mjs cria a planilha usando os intermediários. Scripts, protocolo, fontes fixadas e hashes acompanham a publicação. Nenhum treinamento, otimização, mudança em LV4/Elite, Radar, Android, produção ou base original. Bloqueio de recência mantido. Sem odds verificadas, não há ROI ou inferência de rentabilidade.
