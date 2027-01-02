# Rotina diária e retomada — F360 prospectivo

Comando de retomada para este chat/Work:

**F360 PROSPECTIVO 30D — RETOMAR CP00/ÚLTIMO CHECKPOINT no repositório azevedosouza22/futstats, branch research/f360-hub-chats-2026-11-21, diretório research/OPERACAO_CHATS_FUTEBOL/HUB_F360/AUDITORIAS/F360-PROSPECTIVO-30D. Ler protocolo, pré-declaração, comprovante de congelamento e estado. Executar o ciclo atual de pré/pós-jogo; preservar versões e pendências; publicar Drive/GitHub; não gerar regras/modelos novos.**

## Recuperação em cada execução

1. Buscar a ref atual e o estado/índice no GitHub. Recuperar os controles e os arquivos apontados por IDs Drive. Não depender do scratch de execução anterior. Confirmar hashes/versões; não substituir fontes por arquivos de mesmo nome sem identidade conferida.
2. Ler ESTADO_MISSAO_30D, COMPROVANTE_CONGELAMENTO_PROTOCOLO e REGISTRO_PREDECLARACAO. Mesclar em cópia de execução o timestamp efetivamente comprovado `publicacao_protocolo_em`; não editar a pré-declaração imutável. Nenhum sinal entra sem esse gate.
3. Consultar agenda oficial de hoje e dias futuros próximos já publicados. Priorizar jogos com início mais próximo; não excluir ligas por conveniência. Não afirmar agenda completa se alguma fonte falhar.
4. Recuperar a matriz realmente emitida pelo processo vigente. Procurar originais no chat/documentos pré-jogo e fontes indicadas pelo HUB. Se inacessível, pendência documental; **não usar o toolkit para gerar previsões nem criar Under**. A emissão do processo vigente é uma dependência de cobertura.
5. Criar fonte bruta, payload12células e recibo em novos caminhos PREJOGO/AAAAMMDD/ID/vNN. Validar metadados e hash canônico. Publicar fonte/payload Git e Drive antes do jogo e ler timestamps/checksums de volta. Registrar o recibo final em commit subsequente; considerar prospectiva somente a publicação de payload/fonte comprovadamente pré-jogo, não a data digitada no recibo.
6. Atualizar índices/ledger somente por acréscimo; não apagar versões. Aplicar correções apenas antes do prazo original, preservando vNN anteriores. Selecionar a última revisão válida e uma célula por partida/mercado/período. Nos resultados, conferir também início efetivo: publicação tardia vira SIMULAÇÃO TARDIA ou pendência documental, fora do principal.
7. Após encerramento, abrir Flashscore FT/1T/2T e colher24valores por equipe/período, com fontes/horários e origem. Trabalhar em lotes de até5jogos e salvar a cada lote. Reutilizar dados já validados por ID/hash; não repetir coleta completa. Dados ausentes ficam pendentes. Apuração parcial não autoriza integrar partida incompleta à base.
8. Apurar as linhas congeladas, manter histórico de revisões de resultado e separar os grupos de origem. Nunca duplicar Elite no convencional. Manter apostas reais em controle distinto, sem executar apostas.
9. Integrar somente os novos jogos completos:arquivo incremental diário55colunas e nova base exclusiva. Preservar o prefixo byte a byte, todas as versões históricas, deduplicar ID/chave e publicar recibo/manifesto. Não modificar produção.
10. Publicar fechamento diário, controles e rankings; após virar o dia, contabilizar o dia anterior inclusive se não houver jogos, desde que confirmado. Se não houve acesso, FALHA_DE_ACESSO/pendência, não SEM_JOGOS. Publicar semana e acumulado nas datas previstas; o resumo semanal é descritivo.
11. Atualizar HUB/estado/índice, PR104 e issue105 quando houver novo checkpoint/fechamento material. Criar commit somente em pesquisa e com lease na ref; conflito exige reler e reconciliar append-only, nunca forçar. Recalcular manifesto da nova versão, preservar manifestos anteriores. Confirmar bytes no Drive e ref no Git.

## Agendamento e limites

A programação pretendida é uma verificação horária de novas matrizes/resultados, desde a instalação até o fim de21/01BRT, mais sete revisões diárias22–28/01 para pendências/robustez. Só existe execução automática se ROTINA_AGENDADA.json contiver IDs ativos e leitura de confirmação do serviço. Não criar automações duplicadas se esses IDs já existirem.

O ciclo horário deve ser idempotente: se não mudou fonte/agenda/estatística/checkpoint, não recolher nem republicar o mesmo material. Priorizar fontes pré-jogo antes do prazo. Agendamento pode atrasar; não garante capturar todo sinal ou emitir matriz. Se o jogo começar antes de conseguir congelar, registrar lacuna/SIMULAÇÃO TARDIA e continuar os demais. Não fazer backfill prospectivo.

Em caso de concorrência, primeiro reler a ref e os registros de execução; nenhuma atualização pode apagar dados de outro ciclo. O limite de uma execução não encerra a missão: salvar lote/IDs/pendências para a próxima. Se a automação ficar indisponível, executar o comando de retomada acima; não alegar continuidade automática.

## Ferramentas locais de conferência (não modelos)

```
python -m unittest test_prospectivo
python prospectivo.py validar-base BASE.csv --sha256 HASH_CONGELADO
python prospectivo.py validar-snapshot payload.json receipt.json protocolo_ativo.json --base BASE_EXATA.csv
python prospectivo.py validar-estatisticas valores_24.json
python prospectivo.py integrar-base BASE.csv INCREMENTAL.csv NOVA_BASE_EXCLUSIVA.csv recibo.json
python prospectivo.py rankings AUDITORIA_CANONICA.csv RANKING_NOVO.csv --bootstrap 2000
python prospectivo.py robustez AUDITORIA_CANONICA.csv REGISTRO_PREDECLARACAO.json ROBUSTEZ_NOVA.json
```

Arquivos de saída devem ser novos; não sobrescrever snapshots. `protocolo_ativo.json` é uma cópia da pré-declaração com o timestamp comprovado do congelamento, referenciando seu hash original. Ledger e auditoria de entrada devem possuir todas as flags verificadas:prospectivo_verificado,revisao_efetiva,coorte_primaria. Os comandos não autenticam por conta própria alegações digitadas de horário:é indispensável consulta aos conectores Git/Drive.

## Entregáveis e dias restantes

No CP00, apenas infraestrutura/controles e plano de entregáveis finais. Não há jogos ou taxas prospectivas ainda. PDF/XLSX finais serão produzidos quando houver dados e fechamento da janela, conforme PLANO_ENTREGAVEIS_FINAIS.json. Não declarar a missão30dias concluída por ter instalado o CP00.
