# Robustez e limitações

## Universo auditado

5.966 partidas, 34 rótulos originais, 15 famílias de competição (14 ligas com sinais e Liga Europa sem amostra), 24 grupos competição-temporada, dos quais 23 têm temporada explicitada. Quatro rótulos de temporada: 2025, 2025/26, 2026 e 2026/27. A elegibilidade alcança 4.775 jogos: 49.062 sinais e 8.238 ABSTER. Há 1.188 jogos sem janela e três exclusões. Suas 14.292 células N/D são não elegibilidade, não dados estatísticos novos pendentes. Zero campos estatísticos ausentes, zero IDs ou confrontos duplicados.

## Resultados e cobertura

No histórico anterior a 12/12, 4.688 jogos, 48.118 sinais: 33.943 acertos e 14.175 erros, 70,54%. IC Wilson 70,13-70,95%; IC por partida 69,89-71,19%; bootstrap semanal 69,87-71,23%. Cobertura de 85,53% entre células de jogos elegíveis e 68,21% entre todas as células cadastradas. Abstenções e falta de janela são mecanismos diferentes.

Elite: 4.695/6.036 (77,78%) ante 29.248/42.082 (69,50%) no convencional. Essa diferença é uma associação de seleções diferentes: Elite usa linhas e mercados distintos. Não estima o ganho causal de um novo filtro nem autoriza promoção. Elite ocupa apenas 10,73% das oportunidades elegíveis comuns; sua taxa interna de liquidação de 100% não significa cobertura de 100%.

## Dependência

Sinais FT/1T/2T e mercados compartilham as mesmas partidas. O IC por partida fica mais amplo que Wilson no consolidado. Jogos sucessivos também compartilham equipes e amostras L5; o bootstrap por semana avalia parte dessa dependência, mas não elimina ciclos longos, correlação entre equipes ou mudanças de elenco. Os 86 jogos documentais recentes ocupam só duas semanas civis; não há IC semanal defensável para esse recorte. Ligas com poucos jogos mantêm o IC por partida N/D.

## Amostra e estabilidade

Turquia e Holanda têm apenas sete partidas históricas elegíveis cada; Dinamarca, nove. Seus percentuais elevados ou baixos não têm robustez comparável às centenas de jogos nas demais ligas. Nenhuma conclusão de superioridade é sustentada só pela posição no ranking. A maior base disponível concentra MLS e Argentina e cobre temporadas de extensões diferentes. Média global não representa a média de uma liga típica.

EVOLUCAO_MENSAL_TEMPORADA.csv separa cada mês e temporada. CATALOGO_LIGAS_TEMPORADAS.csv mostra tamanho e cobertura. Variações mensais misturam calendário, elenco, equipes promovidas e composição dos mercados/linhas. Não foi feita imputação de escalações, lesões ou causalidade. Os grupos são comparados conjuntamente com n e IC; extremos de poucos jogos ficam cinza nos mapas.

## Integridade temporal e vintage

Há 598 alertas de data no snapshot. O controle nativo exige data cadastrada e título anteriores ao alvo. Uma sensibilidade elimina alvos e amostras com alertas, preservando 33.802 sinais e taxa de 70,64%, contra 70,54% principal. A proximidade é descritiva; as coortes mudam. A fonte é o snapshot atual: não há prova de que todos esses dados ou correções já estavam disponíveis na data histórica. Datas de jogo anteriores não comprovam disponibilidade de ingestão. Assim, esta é uma reprodução cronológica retrospectiva, não um backtest vintage autenticado. A consulta não homologou a completude de calendários.

## Comparação com 12 a 17/12

O documental permanece em 651/919, 70,84%, Elite 86/105, 81,90%. Existem 191 células com linha/abstenção diferente e 143 com frequência diferente entre o documental e o replay da grade original sobre as mesmas 86 partidas. Isso inclui linhas intermediárias fora da grade original e diferenças de amostra: os estudos congelados usaram base defasada, enquanto o replay tem acesso cronológico aos jogos já integrados de dezembro. Não se substituiu nenhuma previsão antiga para aumentar os acertos.

## Erros e defasagem

Histórico agregado: gols 71,85%, finalizações 71,83%, chutes no gol 69,55% e escanteios 69,18%. Escanteios têm 3.959 erros e a maior taxa de erros (30,82%) entre esses mercados; em algumas ligas o mercado pior é outro. FT 69,00%, 1T 70,17%, 2T 72,30%. Frequências 7/10:67,16%, 8/10:72,32%, 9/10:76,28%, 10/10:80,28%. Há regressão em relação à frequência in-sample; nem 10/10 representa certeza futura. As frequências 7/9,8/9,9/9 foram preservadas separadamente.

DIAGNOSTICO_ERROS.csv mostra, por liga/mercado, médias históricas, linhas, valores realizados e gaps de recência de acertos e erros. DEFASAGEM_DESCRITIVA.csv estratifica gaps; esses grupos não são randomizados, e não permitem atribuir causalidade à defasagem. Não houve escolha de um novo limite de recência. SENSIBILIDADE_QUALIDADE.csv mantém análises de qualidade separadas das regras oficiais. Nenhum filtro foi promovido.

## Comparações múltiplas

Há milhares de cruzamentos dependentes. Não se escolheu o vencedor e depois se apresentou seu IC como se fosse confirmação independente. Os IC95 individuais não são simultâneos. A família explícita de contrastes por liga usa BH e influência conjunta por partida, mas continua exploratória, com composição diferente entre métodos. Nenhum valor-p isolado demonstra benefício operacional ou retorno financeiro.

## Pendências de homologação

- Autenticar vintage de ingestão e datas oficiais dos alertas quando necessário.
- Validar integridade dos calendários e das identidades fora da auditoria estrutural.
- Ampliar a cobertura das três ligas com apenas 7-9 jogos elegíveis e da Liga Europa sem temporada.
- Validar fora da amostra uma eventual hipótese futura, somente após autorização.

Nenhum modelo ou parâmetro foi alterado. Base 5.966 preservada. Sem promoção, treino, merge ou deploy. Sem cálculo de ROI.
