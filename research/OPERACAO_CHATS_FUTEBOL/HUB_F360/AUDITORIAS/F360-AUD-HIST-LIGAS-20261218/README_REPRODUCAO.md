# Reprodução da auditoria histórica F360

Os dados-fonte estão em fontes/, com cópia byte a byte da base de 5.966 partidas e auditoria documental 12-17/12. A origem permanece preservada no Drive. O diretório contém dados experimentais, não uma atualização do Android ou dos modelos oficiais.

1. Executar analisar.py com Python, NumPy e SciPy. Opcionalmente definir F360_BASE_55COL e F360_DOCUMENTAL_12_17 para outras localizações das mesmas fontes. O SHA-256 da base deve coincidir com o protocolo.
2. Executar paridade.mjs em Node24 com suporte a stripTypeScriptTypes. Ele executa o corpo original do núcleo LV4, fixado no commit6ef66d14, sobre as amostras normalizadas.
3. Executar verificar.py para reconciliação independente de 71.592 decisões, liquidação dos sinais, Wilson via SciPy, cronologia e preservação do congelamento.
4. Executar relatorios.py para PDF, gráficos e discussão metodológica. Requer Matplotlib, ReportLab e fontes DejaVu Sans.
5. A planilha foi criada com Artifact Tool JS. workbook.mjs recebe F360_AUDIT_OUTPUT como diretório dos intermediários. Para limitar memória, exporta o resumo e seis blocos de 12.000 decisões com --chunk=0 até --chunk=5. montar_xlsx.py une os blocos OOXML, preservando células e estilos. Os caminhos temporários estão explícitos no script. ajustar_estilo.py corrige apenas margens de navegação, espaçamento e alturas.
6. validar_xlsx.py aplica e confere os padrões de formato e fórmulas e compara 1.288.656 células individuais com o CSV. A abertura e o recálculo também foram testados em uma cópia no LibreOfficeDev26.8, comparando 21.333 valores de fórmulas e 11 indicadores do resumo. A aplicação MicrosoftExcel não foi testada.

Os módulos helpers/ são validadores de planilha. Não alteram métodos de futebol. O arquivo final publicado mantém os bytes exportados pelo Artifact Tool e a união de blocos; a cópia de teste do LibreOffice não substitui o arquivo publicado.

As coortes se sobrepõem. Não somar RETROSPECTIVO_TOTAL, REPLAY_12_17 e DOCUMENTAL_12_17. O gráfico principal e os mapas usam HISTORICO_ATE_11DEZ, anterior ao período documental recente. As decisões documentais originais não são reescritas.

Nenhum treinamento, otimização ou promoção de filtros. A base original e o bloqueio de recência permanecem preservados. As limitações de vintage, calendário, data e amostras pequenas estão no relatório de robustez.
