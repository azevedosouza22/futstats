# Reconciliação documental F360 • 30/12/2026

Foi localizado o [fechamento documental de 29 e 30/12](https://drive.google.com/drive/folders/1ZDZf2F61eUz03vT_KxAS-vf37Mq2zys3), publicado às 22h44 BRT. A nova base contém 6.036 partidas e 55 colunas, com 13 IDs inéditos sobre a versão de 6.023. Os bytes da base de 6.013 continuam prefixo exato da de 6.023, e estes continuam prefixo exato da candidata de 6.036. Os três arquivos anteriores permanecem disponíveis com seus hashes.

A [reconciliação](RECONCILIACAO.json) verifica duplicações, datas, equipes, somas FT/1T/2T, alvo até finalizações, incremental e seis hashes do manifesto. O arquivo de estatísticas possui 156 linhas com duas equipes em cada uma, totalizando 312 valores. As 144 células documentais correspondem a 12 jogos. O cotejo dos resultados dos arquivos reproduziu 99 acertos, 32 erros e 13 abstenções, todos fora da coorte. Isso é reuso dos arquivos publicados. Este ciclo não realizou nova leitura do Flashscore nem comprovou o início efetivo das partidas.

As matrizes são identificadas como extratos sem exportação nativa. Sua recuperação tardia não resolve a prova temporal das 29 pendências. Não há emissão original nova na fila nem em PREJOGO, permanecendo zero snapshots e zero sinais no denominador. O balanço da primeira semana continua parcial. As taxas e IC da coorte continuam N/D, e não foram recalculados a partir de resultados documentais. O bootstrap do relatório externo não substitui o protocolo congelado.

## Compatibilidade documental da candidata

O validador protegido da missão rejeitou a base de 6.036 com `ValueError: Liga não mapeada: süper lig 2026/27`. A versão anterior do adaptador reconhecia essa grafia exclusivamente para o hash da versão de 6.023. O adaptador foi estendido exclusivamente ao SHA-256 conferido da base de 6.036. As bases de 6.023 e 6.036 passaram pela mesma validação original sob a equivalência de grafia, e a restauração do normalizador foi conferida. As 30 verificações locais de captura continuam aprovadas. A de 6.036 permanece registrada como **candidata documental reconciliada, sem promoção**. A base de uma próxima emissão precisa ser comprovada. Não substituir pela de 6.023 para contornar um erro nem alterar os validadores protegidos. A correção se limita ao adaptador documental, que não consta da lista de 54 arquivos protegidos. Nenhum motor ou critério prospectivo foi alterado.

## Continuidade

Os prazos de 31/12 permanecem 10h10, 12h10 e 14h BRT, com janela de aviso iniciada duas horas antes. As fontes oficiais das 15 ligas foram consultadas. As lacunas de cobertura já registradas continuam, inclusive calendário dinâmico da La Liga. Houve falha transitória na leitura da notícia antiga da MLS. Ela não comprova dia sem jogos e não altera os prazos em aberto da liga saudita.

**Retomar** — F360 RETOMAR CAPTURA. Reler a ref, o estado e a fila. Acionar F360 PUBLICAR LV4 na origem da próxima emissão. Guardar o bruto primeiro e verificar quatro publicações antes do prazo, com prova separada do início efetivo. Manter as 29 pendências até haver evidência suficiente.

[Fontes e hashes](FONTES_CONFERIDAS.json) · [Manifesto original](MANIFESTO_ORIGEM.txt) · [Pasta deste controle](https://drive.google.com/drive/folders/1lfvwBbHreB579ESdAG1-nIM2_UChZDWh).

Somente controles foram acrescentados neste ciclo. As bases, os modelos, o protocolo, os scripts protegidos, o bloqueio de recência e o Egito permanecem preservados. O recibo externo, após publicação, comprova ref, hashes, bloqueio e restauração dos previews e verificação de ausência de deploy.