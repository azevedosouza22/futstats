# Diagnóstico do GitHub Actions

A checagem da ref 407f427cce3699294a55f84e1c03d86ff586d4c0 falhou na etapa validar. Evidência publicada pelo GitHub em https://github.com/azevedosouza22/futstats/actions/runs/52757964128/job/163291121981.

O script protegido abre INDICE_REGISTROS.csv em UTF-8 simples e acessa registro_id. O cabeçalho histórico começa com BOM UTF-8. Esse caractere integra o nome da primeira coluna nessa forma de leitura, causando KeyError. O índice ainda contém um intervalo documental de datas e tipos históricos que o script antigo não cobre.

O script central e o workflow foram preservados. Não remover o BOM nem reformatar o histórico apenas para obter aprovação da checagem. A conferência documental deve continuar usando o verificador já publicado em POSJOGO/F360-POS-20261228-RECUP-WORK/verificar_hub.py, cuja leitura usa UTF-8-SIG e aceita os tipos documentais históricos sem autorizar treino.

Uma futura correção permanente exige uma mudança separada e revisada no workflow ou no script protegido. Essa alteração não foi aplicada nesta missão. A falha conhecida continua explícita. A validação documental local não deve ser apresentada como aprovação do GitHub Actions.
