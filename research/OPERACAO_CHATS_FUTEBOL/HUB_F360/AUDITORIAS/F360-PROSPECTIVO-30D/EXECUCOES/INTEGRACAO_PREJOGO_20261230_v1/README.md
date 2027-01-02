# F360 • Entrega de matrizes pré-jogo em 30/12/2026

**Missão em aberto. Nenhuma emissão prospectiva foi homologada neste controle.** O próximo passo é executar o [comando do LV4 Elite](COMANDO_LV4_ELITE.txt) no próprio chat de análise enquanto o original está acessível. O recebimento duplo ainda precisa ser comprovado com a primeira emissão real.

## Onde o envio parava

O HUB informa que a sincronização entre conversas está desligada. A análise de 30/12 encontrada no histórico exibe os oito jogos e remete à base de 6.023 partidas. O horário atribuído à resposta é 10h44min06s BRT. O link da base identifica os dados de apoio. Não localizamos comprovante de exportação daquela mensagem aos dois destinos.

Na ref de partida [cafea2d1](https://github.com/azevedosouza22/futstats/commit/cafea2d12dcf14993a873752c72ad149aaabe202), a missão não tinha fonte original em PREJOGO, o índice de snapshots continha apenas cabeçalho e não havia sinais congelados. No Drive, a [fila](https://drive.google.com/drive/folders/1VOhWlLAxgj1ZceiCSfA0I_htDplcC4pM) continha apenas a instrução. O índice tinha uma diferença de quebra de linha entre os destinos, sem linhas de dados em nenhum deles. Não reescrevemos os originais. O histórico de revisões e os arquivos consultados não demonstram uma entrega prévia.

O utilitário de captura disponível fazia conferência local. Faltavam a chamada de envio a partir da análise e a confirmação dos provedores no mesmo fluxo. A rotina citava um módulo de alertas que ainda não constava daquela ref. A ausência de arquivo no destino, sozinha, não identifica quem deixou de executar uma etapa.

## Alteração operacional

1. Depois de cada análise, o emissor entrega a fonte integral, identificada pelo SHA-256, à fila. O [procedimento](../../CAPTURA/PUBLICAR.md) preserva o bruto mesmo se faltar a matriz. Se o chat não puder escrever, deve devolver o original ao usuário e avisar imediatamente.
2. O [emissor](../../CAPTURA/emissor.py) verifica a versão, as 12 células, os metadados, o corte da base e o prazo. Uma grafia de Süper Lig na base de 6.023 partidas impedia a leitura pelo validador. A equivalência documental só vale para o hash daquela base e é removida ao terminar a conferência. Não se altera o arquivo, a regra estatística ou o protocolo.
3. O [publicador](../../CAPTURA/publicar.js) usa os [conectores](../../CAPTURA/canais.js) para guardar fontes e matrizes nos dois destinos, reler os bytes e publicar o recibo. Toda mudança da branch depende do bloqueio verificado de previews da Vercel, da ref esperada e da restauração da configuração. Um commit ainda fora da branch é insuficiente.
4. O [monitor](../../CAPTURA/alertas.py) calcula mudanças de estado por jogo e versão. A [rotina conferida](ROTINA_CONFERIDA.json) deve comunicá-las. A falha de envio gera aviso no ato da execução. A ausência sem invocação depende do primeiro ciclo a até 120 minutos e do vencimento. A consulta periódica pode sofrer atraso. Não existe escuta automática do outro chat. Os oito vencimentos de 30/12 já estavam registrados. Não foram reenviados.
5. Para cada partida, a fonte e a matriz precisam estar nos dois destinos antes do menor prazo aplicável. A confirmação prévia fica aguardando prova separada do início real. Só então cabe revisar a elegibilidade e a revisão válida por célula. Não há admissão automática.

## Pendências examinadas

| Evidência localizada | Quantidade | Situação |
| --- | ---: | --- |
| Preparação em 22/12 | 2 | Primeira entrega e cobertura das 15 ligas em aberto |
| Extratos de 26 e 28/12 | 10 | Sem publicação dupla tempestiva comprovada |
| Referências no chat de 29 e 30/12 | 12 | Sem original com recibos prévios demonstrados |
| Matriz não localizada | 5 | Quatro jogos de 27/12 e Casa Pia × Famalicão em 29/12 |
| **Total de registros abertos** | **29** | **27 jogos distintos e dois controles de preparação** |

A [auditoria individual](AUDITORIA_29_PENDENCIAS.csv) registra IDs, prazos, evidências e ações. Os [22 comprovantes de controle](CONFERENCIA_22_CONTROLES.csv) são documentos de acompanhamento. Não equivalem aos 22 casos com extrato ou referência de conversa nem a recibos de matrizes. O horário de uma mensagem não foi usado como timestamp de publicação. Não houve reconstruções, novas abstenções, liquidações ou admissões. O denominador permanece vazio, com taxa e IC95% indisponíveis.

## O que foi verificado

- [Integridade](INTEGRIDADE.json) das bases de 55 colunas com 6.013 e 6.023 partidas. Os bytes da primeira são um prefixo exato da segunda. Quatro registros egípcios continuam segregados. Os 54 arquivos da referência protegida foram conferidos.
- [30 testes locais](TESTES_LOCAIS.txt) aprovados. Um ensaio adicional isolado com matriz fictícia e canais simulados gerou um recibo e a repetição reutilizou o mesmo recibo. Nenhum dado sintético foi colocado na fila ou na coorte.
- [Documento administrativo](PROVA_TRANSPORTE.txt) de 501 bytes para releitura nos serviços reais. O SHA-256 esperado é `ad87b61753a98b75b69f7368cb3d1697cbb61cb048cece62ce5543d01c0dc1e2`. O primeiro envio no [Drive](https://drive.google.com/file/d/1UQ8ICsb5PRb5nHDKKeOmb511Cp-Eolwv/view?usp=drivesdk) foi às 18h50min02s BRT. A confirmação da branch e os horários observados ficam no comprovante posterior VERIFICACAO_FINAL.json da [pasta de evidências](https://drive.google.com/drive/folders/1ktUaQJB36ElizaknydJ7SybyrtJiANHl). O documento não contém análise.
- O manifesto cobre o conteúdo do pacote antes da própria assinatura de integridade e dos recibos externos. PUBLICACOES_DRIVE.json é preparado após a releitura do pacote. O comprovante final no Drive referencia o commit efetivo, a proteção e os comentários no GitHub. Isso evita inserir o hash do commit nele mesmo.

## Próxima ação

Em 31/12, conferir novamente a agenda oficial e os [prazos BRT](PROXIMOS_PRAZOS_BRT.csv). O primeiro confronto registrado é Al Ettifaq × Al Fayha (KnkjrKTa). A janela de alerta começa às 08h10 e o limite previsto é 10h10. Uma antecipação exige aplicar o limite mais cedo. Entregar o original logo após a análise mesmo fora da janela de alertas.

**Retomada** — F360 RETOMAR CAPTURA. Reler estado, ref, fila, agenda e recibos. Executar F360 PUBLICAR LV4 na origem da próxima emissão. Sem prova de início ou sem os dois destinos no prazo, manter pendência. Preservar recência bloqueada e bases. Não fazer merge ou deploy.
