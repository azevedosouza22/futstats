# Complemento à leitura do pacote de integração

A [agenda oficial original](https://images.spl.com.sa/image/private/fl_attachment/prd/m54jmnwpd2embhoz8bvb.pdf#page=8) exibe os jogos 149, 146 e 152 da rodada 17 na página 8 da versão consultada. O fragmento de navegação herdado no controle e na cópia inicial dos prazos indica página 3. Para localizar os confrontos, usar a página 8 ou buscar os números dos jogos. A [antecipação do jogo 152](https://images.spl.com.sa/image/private/fl_attachment/prd/azyhwhq5kay9wqq335vy.pdf) mantém o horário adotado de 14h BRT. Os prazos de 31/12 continuam 10h10, 12h10 e 14h BRT.

## Validações locais antes do avanço da branch

O verificador documental de 28/12 confirmou 127 registros e zero estratégias aprovadas. Os 30 testes de captura passaram. Esses controles são distintos do workflow de integridade do GitHub.

Reproduzimos localmente a falha do script protegido scripts/f360_hub_validar.py (blob 0767746d60bef30c568d9403b2a49bea2f27e88f) tanto no índice de 126 registros da ref cafea2d12dcf14993a873752c72ad149aaabe202 como no novo índice de 127. Com a leitura UTF-8 simples do script, o BOM EF BB BF torna o primeiro campo diferente da chave registro_id e causa KeyError. Mesmo após reconhecer o BOM, há 12 tipos documentais preexistentes fora da lista aceita. O acréscimo atual é do tipo CONTROLE, já reconhecido.

Para correção futura em escopo autorizado, ler o CSV com utf-8-sig, exigir o cabeçalho correto e testar a lista explícita dos 12 tipos documentais, sempre com treinamento vedado. Manter rejeição de IDs duplicados e tipos desconhecidos. Nenhum script protegido, workflow ou tipo antigo foi modificado. Não removemos o BOM nem regravamos o histórico.

Este complemento e os recibos de publicação foram produzidos depois do pacote compactado e têm verificação separada.
