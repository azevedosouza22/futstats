# F360 · Fechamento documental de 28/12/2026

**33 acertos, 10 erros e 41 abstenções.** A taxa de 76,74% tem IC95% Wilson de 62,26% a 86,85%. Foram conferidos 168 valores diretamente no Flashscore. Os sete confrontos têm 24 valores cada. Não há pendência estatística neste lote.

| População | Partidas | Sinais | Acertos | Erros | ABSTER | N/D | Taxa | IC95% Wilson |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Portugal | 3 | 33 | 26 | 7 | 3 | 0 | 78,79% | 62,25–89,32% |
| Egito experimental | 4 | 10 | 7 | 3 | 38 | 0 | 70,00% | 39,68–89,22% |
| Descritivo conjunto | 7 | 43 | 33 | 10 | 41 | 0 | 76,74% | 62,26–86,85% |

O LV4 convencional teve 13 acertos e 3 erros. O Elite teve 20 acertos e 7 erros. O conjunto serve à descrição do dia. Com sete partidas, o IC por reamostragem agrupada é N/D. Nenhuma alteração de modelo, filtro, parâmetros, Elite, seleção de ligas ou Under. O bloqueio de recência continua ativo.

## Percurso da auditoria

1. [Sete extratos e 84 células](../../PREJOGO/F360-EXTRATOS-20261228/README.md). Horários anteriores à agenda, sem exportação nativa ou comprovação dupla. Os extratos permanecem fora da coorte.
2. [168 observações](ESTATISTICAS_FLASHScore_28DEZ.csv) e [comparação de fontes](DIVERGENCIAS_FONTES.csv). As diferenças de minuto e autoria não mudam as apurações.
3. [Quatro linhas do Porto](RESOLUCAO_4_PENDENCIAS.csv). Nove e onze finalizações, quatro e dois chutes no gol por tempo, respectivamente. Três acertos e um erro.
4. [Reconciliação dos 39](RECONCILIACAO_39_SINAIS_PRELIMINARES.csv) e [totais por jogo](CONCILIACAO_POR_JOGO.csv). Os totais coincidem. Os rótulos nativos linha a linha não foram recuperados.
5. [Auditoria dos 43](AUDITORIA_INDIVIDUAL_43_SINAIS.csv), [ranking completo](RANKING_COMPLETO_IC95.csv), [diferenças](COMPARACOES_PP.csv), [aprendizagem](RELATORIO_APRENDIZAGEM.md) e [limites](LIMITACOES_DOCUMENTAIS.md).
6. [16 pendências até 28/12](AUDITORIA_16_PENDENCIAS.csv), [cobertura](COBERTURA_23_28.csv) e [18 recibos de controle](RECIBOS_CONFERIDOS.csv). O [adendo de identificação](../../AUDITORIAS/F360-PROSPECTIVO-30D/EXECUCOES/AGENDA_COMPLEMENTO_20261229T231028_BRT_v1/CONCILIACAO_IDS_26_29.csv) registra os IDs Flashscore dos 19 jogos até 29/12, inclusive os recuperados depois do fechamento. Os horários efetivos seguem N/D. Os dois casos de preparação e os 19 prazos permanecem abertos.
7. [Incremento português](BASE_INCREMENTAL_55COL.csv) com três partidas inéditas. [Base de 6.023](https://drive.google.com/file/d/1enSwhcenRb2yKxKxoRJQSiOS-2VG9YQY/view?usp=drivesdk) com os primeiros 3087410 bytes idênticos à [base de 6.020](https://drive.google.com/file/d/1kiyUux3IKmqpunyHqu1VDd_7r4wWlrtg/view?usp=drivesdk). [Egito](BASE_EXPERIMENTAL_EGITO.csv) em arquivo separado. A referência de 6.013 do CP00 permanece congelada.
8. [Agenda pendente de originais](../../AUDITORIAS/F360-PROSPECTIVO-30D/EXECUCOES/AGENDA_COMPLEMENTO_20261229T231028_BRT_v1/PROXIMOS_30_31.csv) e [checkpoint separado da coorte](https://drive.google.com/file/d/12yCZslDRoOGWRZARGjAtPa9kyoXxHXkS/view?usp=drivesdk). Fluxo 5K e resultados financeiros fora do escopo.

## Reprodução e integridade

[Registro técnico](REGISTRO_REPRODUTIBILIDADE.json) · [Pasta com as 18 entregas](https://drive.google.com/drive/folders/1i8qREmfrBWDPcX5uL-ot2moL01zbC277) · [Recibo com ID, bytes e SHA-256](PUBLICACOES_DRIVE.json).

Neste diretório, com Python 3.10 ou posterior, execute o comando abaixo apontando para a base de 6.020 registros baixada do Drive.

```sh
python apurar.py --base /caminho/base6020.csv --saida reproducao
```

Sem a opção de base, a liquidação, os rankings e a conciliação continuam disponíveis. A reexecução com a base anterior reproduziu 12 arquivos byte a byte. Não usar o próprio diretório da publicação como saída. O arquivo MANIFESTO_SHA256.txt corresponde ao diretório de 18 arquivos do Drive. O manifesto local do GitHub é MANIFESTO_HUB_SHA256.txt, incluindo a matriz em PREJOGO por caminho relativo.

O validador geral do HUB, protegido pelo CP00, não reconhece a marca UTF-8 do índice, tipos documentais legados nem intervalos de dia já existentes. A conferência de compatibilidade foi executada em cópia de pesquisa. O script original foi preservado.
