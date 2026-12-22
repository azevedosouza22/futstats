# Recuperação do protocolo Under — F360 / 6.013 partidas

**Decisão C: PROTOCOLO ORIGINAL NÃO RECUPERADO — REPRODUÇÃO BLOQUEADA.**

O escopo desta decisão é o seletor **Under LV4/Elite responsável pelos 45 sinais documentais de 20/12/2026**. Foram recuperadas rotinas Under legítimas de outras linhagens. Elas não constituem evidência suficiente de origem desses 45 sinais e não foram utilizadas como substitutas.

## Fontes e linhagens comprovadas

| Linhagem | Fonte original / versão | Regra comprovada | Limite de atribuição |
|---|---|---|---|
| Legado Radar V2/V3 | radarProspective.ts, commit 5223157, 21/10 00:08 UTC | Tipos, baselines e avaliação Over/Under | Não é LV4/Elite |
| Etapa 58 | radarPeriodLineComparison.ts, commit 24d16df, 26/10 02:29 UTC | Contagem em grade ilustrativa, mínimo 5 observações; Under complementar ao Over em meias linhas | Fonte declara caráter descritivo, sem previsão/seleção |
| Etapa 63 | radarCustomPeriodLine.ts, branch 28492c6 | Linha informada pelo usuário; >, < e igualdade/push; 0–500 em passos de 0,5 | Não escolhe a linha |
| DailyPatternSignals / PR92 | dailyPatternSignals.ts, 88b485a, 29/10 | Janela por mando, 8–10 jogos e >=80%; recentes 4/5; adversário >=60% com >=5; limites de sinais/calendário | Experimento diferente, sem Elite; PR DRAFT não incorporada |
| LV4 original | radarV4LabToday.ts, fcbe945 em 30/10; referência 6ef66d14 | Últimos 5 de cada equipe, mesma liga/temporada, deduplicação; >=8 IDs/observações; maior linha Over com >=70% | Não possui seletor Under |
| Elite documental provisório | LV4_ELITE_2026-11-04_TRIAGEM_BRASILEIRAO.json, cc2f5b4 | 10 observações, >=9 Over; margem média−linha 0,8 gols / 3 finalizações / 1,5 alvo / 2 escanteios | Triagem provisória Over, não função Elite Under homologada |
| Procedimentos Drive | 04_PROCEDIMENTO_CONSULTA_LV4_ELITE.md (15/11) e REFERENCIA_PROCEDIMENTO_LV4_ORIGINAL.md (18/11) | Consulta Under personalizada é descritiva; descartar/abster não implica trocar Over por Under | Não formaliza seletor Under LV4/Elite |
| F360v1 com odds | Aplicação F360v1_28NOV2026.xlsx; código f360v1.py publicado ad9a494 em 01/12 | Linhas da casa, 5+5 deduplicados, de-vig, shrinkage K=20, EV/edge/odds; critérios próprios | Experimento com odds, sem Elite; código Git posterior à aplicação |
| F360v1.2-F | Regras e v12f.py, 7a25baa em 01/12 | k>=7/10, calibração, margem -0,03, odds mínima, odds 1,4–2; até 2 seleções distintas por jogo | Só escanteios FT/1T/2T e gols 1T/2T; exclui gols FT, finalizações e alvo; sem Elite |
| Documental 20/12 | Extratos de conversa normalizados; timestamp referido 20/12 02:00:45 UTC | 45 linhas Under, frequência publicada e estrelas/classificação | Exportação nativa, histórico exato e algoritmo de escolha não recuperados |

## Critérios ainda não comprovados para o seletor-alvo

Não foram recuperados critérios determinísticos de escolha da linha Under, margens por mercado/período, desempate Over/Under, grade completa permitida, condições de Elite Under, abstenção específica ou versão do código que produziria os 45 sinais. A legenda de frequência/estrela não resolve a seleção entre várias linhas possíveis. Não é admissível inverter o operador do LV4 Over para preencher essas lacunas.

A janela candidata 5+5, sem mando, foi usada apenas para conferir contagens das linhas já publicadas: 32/45 coincidem e 13 divergem. Os IDs reconstruídos e as médias/desvios estão marcados como reconstruídos; não são os históricos originais comprovados. Nenhuma linha foi gerada por esse procedimento.

A existência de protocolo Under em outro motor não prova sua incorporação formal no LV4/Elite. 18/45 linhas são numericamente compatíveis com a grade v1.2-F, o que também não demonstra sua origem.

## Decisão de reprodução

0/45 reproduções exatas do **seletor**, 45 classificados REGRA_INDISPONIVEL. Os resultados observados continuam 35 acertos e 10 erros, em 13 partidas de uma única data. Elegibilidade Under histórica N/D; 0 sinais históricos gerados; taxas e intervalos históricos Under N/D. Não foi criada implementação substituta, nem aplicados parâmetros inferidos aos 6.013 jogos.

As fontes integrais, versões, hashes e evidências constam no inventário e no pacote de evidências. Todas as datas são de publicação/versionamento quando conhecidas; não comprovam disponibilidade pré-jogo das estatísticas em cada simulação.
