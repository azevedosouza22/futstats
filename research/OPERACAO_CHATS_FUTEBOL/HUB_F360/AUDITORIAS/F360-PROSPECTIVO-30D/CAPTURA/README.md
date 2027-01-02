# Pré-jogo F360 • entrega e conferência

**Pasta de entrada** — https://drive.google.com/drive/folders/1VOhWlLAxgj1ZceiCSfA0I_htDplcC4pM

Esta pasta recebe os bytes emitidos pelo processo vigente. Um arquivo na entrada ainda está pendente. O chat de análise precisa enviá-lo no ato da emissão. O HUB não copia automaticamente mensagens entre conversas. O acompanhamento horário só consegue reconciliar o que estiver acessível.

## No chat de análise

1. Consulte a ref da pesquisa, a agenda oficial com o prazo original, o índice e as versões existentes. Faça a captura antes de sair do chat de origem. Preserve o arquivo original ou exporte fielmente a emissão no momento em que ela ocorre. Identifique separadamente um extrato recuperado depois. Nunca lhe atribua o horário de uma publicação anterior.
2. Deposite a fonte em `00_ENTRADA_MATRIZES_ORIGINAIS/<sha256>/fonte.bin` sem converter os bytes. Registre ID, tamanho, SHA-256 e criação do Drive. Um mesmo hash permite reutilizar a mesma entrada. Um erro de transferência exige aviso imediato ao emissor e pendência documental. Guarde o bruto mesmo se a matriz vier incompleta. Não transforme ausências em ABSTER.
3. Para uma matriz original completa, use o JSON documentado em `ESQUEMA_SNAPSHOTS.json`. Compare cada uma das 12 células com o bruto. Mantenha Under somente se emitido, classe documental separada, IDs estáveis de célula, IDs de sinal por versão e recência bloqueada. Mantenha campos desconhecidos como nulos justificados. Não preencha dados de um motor substituto. Entregue também matriz e controle à fila para que outra execução possa concluir a conferência.
4. Selecione a pasta da versão na árvore recuperada do Git, com todas as versões anteriores presentes. Na pasta F360-PROSPECTIVO-30D, execute os comandos abaixo. O primeiro preserva a entrada mesmo sem matriz. O segundo exige a agenda com o ID conciliado e grava arquivos novos sem substituir versões.
    
```sh
python CAPTURA/captura.py receber "$FONTE" "$SAIDA"
python CAPTURA/captura.py preparar "$FONTE" "$MATRIZ" "$SAIDA"
```

## Publicação e conferência pelo emissor ou Work

1. Publique de imediato `PREJOGO/AAAAMMDD/ID/vNN/{fonte.bin,matriz.json,controle.json}` no diretório da missão na branch de pesquisa e em `01_SNAPSHOTS_PREJOGO` no Drive, fora da fila. Comece em v01. Só crie v02 ou posterior antes do prazo original, mantendo o vínculo com a anterior. Confira a prevenção de deploy. Use atualização com SHA esperado, sem force. Em conflito recupere a ref, compare bytes e reconcilie. Um commit solto não é publicação na branch.
2. Baixe os bytes publicados para `$PROVAS/git/` e `$PROVAS/drive/`. Em `$PROVAS/provedores.json` registre os metadados obtidos dos provedores. A raiz contém `snapshot_id` igual a AAAAMMDD/ID/vNN, `conferencia_integral_da_emissao` verdadeira apenas após cotejo, e duas chaves `fonte.bin` e `matriz.json`, cada qual com objetos `git` e `drive`. Cada objeto registra `url`, `sha256`, `publicado_em` com fuso e `lido` booleano. No Git inclua `commit`, `blob` e `na_ref`. Use o horário comprovado da publicação na branch ou, conservadoramente, da primeira leitura da ref que contém o arquivo. A data de autoria isolada é insuficiente. No Drive inclua `id` e `modificado_em` e use a criação da versão imutável. Se a evidência for incompleta, conserve a pendência. Arquivos locais ou dados digitados não autenticam o provedor.
3. Confira a base exata informada na emissão. Em caso de base ausente ou incompatibilidade, preserve os artefatos e documente o bloqueio. Não substitua a base da emissão pela congelada. A ferramenta de arquivo não chama serviços externos nem autoriza qualquer seleção.

```sh
python CAPTURA/captura.py conferir "$PASTA_VERSAO" "$PROVAS" "$BASE_EXATA"
python CAPTURA/test_captura.py
```

4. Guarde o recibo em publicação subsequente nos dois destinos. Acrescente índice e registro de sinais conforme o protocolo, com verificação prospectiva pendente até provar o início efetivo. Releia os dois destinos antes de comunicar êxito. O emissor registra o que ficou faltando e o link da fila se não concluir.
5. Ao confirmar o início efetivo, anexe um evento independente. O JSON contém `snapshot_id`, `inicio_efetivo` com fuso, `fonte` e `verificado` após conferência. O comando grava uma evidência vinculada ao recibo. Uma publicação igual ou posterior ao menor dos dois inícios é tardia. Nunca regrave a matriz com o horário real.

```sh
python CAPTURA/captura.py conferir "$PASTA_VERSAO" "$PROVAS" "$BASE_EXATA" --inicio "$PROVA_INICIO"
```

6. Aplique todos os critérios do protocolo original, incluindo revisão efetiva única. O resultado da ferramenta é uma conferência local, sem inclusão automática. Em novo ciclo, examine primeiro a fila, compare hashes com os recibos e processe apenas a diferença. Preserve as versões inválidas fora da apuração. Sem novidade, não replique nem notifique.

## Retomada

F360 • Ler ref e controles atuais, verificar imediatamente a fila de originais no Drive, conciliar novos hashes e o prazo oficial original, salvar as emissões acessíveis em versões novas e conferir ambos os destinos. Preservar pendências, registros anteriores e o protocolo. Não gerar previsões. Sem merge ou deploy.
