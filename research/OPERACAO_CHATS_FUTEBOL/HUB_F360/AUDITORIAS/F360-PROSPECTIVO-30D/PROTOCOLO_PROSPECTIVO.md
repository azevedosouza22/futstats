# F360 — Validação prospectiva de 30 dias / versão 1.0.0

**Coorte agendada: 23/12/2026 a 21/01/2027, inclusive, America/Sao_Paulo (BRT).** CP00 instalado antes da coorte; CP01 só será marcado após a primeira execução no período. O comprovante separado registra os timestamps efetivamente observados da publicação Git/Drive. Este arquivo e REGISTRO_PREDECLARACAO.json ficam congelados nas versões iniciais. A missão é documental/estatística, sem homologação operacional.

## População e referências

A base inicial confirmada tem 6.013 partidas, 55 colunas, última data 20/12/2026, SHA256 93e1832730ce95776057817fe898e5e376415eb9c43871e2159376327e93763b. HUB/índice atuais e pasta do fechamento20 foram reconciliados; não foi identificada atualização posterior integrada no ramo. A busca de metadados Drive não é garantia de exaustão de CSVs não indexados. Na retomada, consultar novamente o estado/índice e manifestos antes de criar nova versão.

Os 34 rótulos de competição da base estão preservados no catálogo, mapeados para 15 ligas: Argentina, Brasileirão, Bundesliga, Eliteserien, Eredivisie, La Liga, Liga Europa, Liga Portugal, Ligue1, MLS, Premier League, Saudi Pro League, SerieA italiana, Superliga Dinamarca e SüperLig. São 15 ligas catalogadas; a referência histórica tinha 14 elegíveis. Não excluir a liga com janela insuficiente: registrar a insuficiência.

Referências externas congeladas: retrospectivo Over 49.574 sinais, 35.027A/14.547E, 70,66%, IC por partida70,02–71,31%; documental12–20 sem18:1.012A/360E em1.372; Missão1:seletor Under LV4/Elite não recuperado, classificaçãoC. Nenhum desses sinais entra na coorte ou em seus denominadores/bootstrap. Não são grupos prospectivos independentes para teste causal.

A coorte principal considera início **efetivo** em BRT dentro das datas, publicação pré-jogo comprovada e controle das12células originais. Agenda e sinais de jogos adiados são preservados. Se a realização ultrapassar a janela, permanecem em acompanhamento suplementar, fora do denominador principal; não virar erro/VOID pelo adiamento. Jogos novos remarcados para dentro da janela só entram com registro pré-jogo legítimo e identidade comprovada. Simulações tardias, retrospectivas, apostas reais e documentos antigos ficam em populações separadas.

Se o CP00 não estiver comprovadamente publicado antes de00h do início, escolher o primeiro dia integral seguinte e deslocar o fim em29dias **antes de observar resultados da coorte**. Depois de iniciada, dias perdidos permanecem lacunas; não reiniciar para obter resultados melhores. Trinta dias não garantem amostra suficiente.

## Agenda, emissão e matriz

Recuperar toda a agenda oficial do universo, fonte/consulta/fase/temporada, confrontando IDs Flashscore. Registrar também jogos não analisados e razão. Não restringir a agenda aos jogos com prognóstico disponível.

Cada matriz controla Gols, Finalizações, Chutes no gol e Escanteios × FT90/1T/2T. Recuperar a matriz emitida pelo **processo vigente**, com evidência bruta integral. Esta infraestrutura não executa uma nova estratégia, não escolhe linhas e não calcula um Under substituto. Regra/modelo/código só recebem versão quando comprovados; origem documental e ausência de reprodução ficam explícitas.

SINAL significa linha realmente emitida, inclusive estudo documental condicionado/OBSERVAR se assim publicado; isso não autoriza entrada. ABSTER/DESCARTAR originais continuam abstenções; não resgatar linhas descartadas. Ausência de matriz ou célula não equivale a ABSTER: registrar PENDENTE DOCUMENTAL. Não inferir Elite só da frequência: preservar a classificação original; classificação ausente fica pendente.

Sobretudo para Under: registrar apenas emissão original. Não inverter operadores Over, usar critérios simétricos presumidos, reaproveitar motores antigos ou inferir seletor pelos resultados. Origem DOCUMENTAL_NAO_REPRODUZIVEL permanece distinta de MOTOR_REPRODUZIVEL_COMPROVADO. Este último exige código/commit e evidência de reprodução. Se não houver Under válido, seu resultado será N/D.

## Congelamento e comprovação temporal

Usar ESQUEMA_SNAPSHOTS.json. O payload registra identidade, horários com fuso, origem, captura/emissão quando conhecida, base exata/versão/hash, commit/modelo comprovado,12células, janela/IDs históricos, média/frequência quando disponíveis, defasagem, bloqueios e versão da matriz. Campos desconhecidos usam null com motivo; não0. Datas de emissão nativa desconhecidas não são inventadas: cópia bruta e snapshot publicados antes do jogo comprovam a captura, sem simular exportação nativa de chat.

ID de célula é estável por partida/mercado/período; ID de sinal inclui versão. Salvar arquivos novos por versão, sem sobrescrever. Payload canônico: JSON UTF8 com sort_keys=True e separators=(',',':'); SHA256 destacado em recibo/índice para evitar autorreferência. Guardar também hash dos bytes efetivamente publicados e hash/fonte da matriz bruta.

Publicar snapshot e fonte bruta no GitHub e cópia no Drive; ler de volta commit, blob, timestamps Git e metadados/checksum/timestamp Drive. Só marcar prospectivo_verificado depois dessa verificação. Horário local digitado ou hash local não prova publicação. Ambos devem anteceder o menor horário entre início previsto original e efetivo conhecido. Início efetivo desconhecido mantém a elegibilidade definitiva pendente até confirmação; não afirmar prova temporal integral apenas pelo calendário.

Correção pré-jogo gera nova versão ligada à anterior. A última versão válida anterior ao prazo é a revisão efetiva. Depois do prazo, não alterar previsões nem usar nova versão no denominador. Índices e visões agregadas podem ser atualizados com trilha de versões; snapshots originais, fontes, ledger e recibos são append-only. Reagendamento não estende silenciosamente o prazo para revisão da previsão original. Conflitos de branch exigem reler/reconciliar a ref; nunca force-push.

Conservar a base exata por hash em arquivo versionado antes de substituí-la por uma nova base de pesquisa. Históricos para diagnóstico/reprodução comprovada usam somente dias anteriores ao confronto; não completar históricos antigos com resultados futuros. O código de auditoria não se torna implementação do modelo.

## Bloqueio de recência

Bloqueio existente permanece ligado, aprovação operacional falsa. Registrar por equipe última partida, datas/IDs da janela, tamanho/cobertura, defasagem e motivo original do bloqueio. Não criar um limiar de desbloqueio. Na ausência de regra operacional recuperada, registrar bloqueado/sem homologação, sem inventar critério numérico.

Faixas0–3,4–7,8–14,15–30,>30dias e N/D são apenas segmentos descritivos. Sinais condicionados efetivamente emitidos podem ser medidos em papel, com bloqueio explicitado; nunca apresentados como entradas autorizadas. Comparar esses estratos sem transformar desempenho em filtro.

## Estatísticas e apuração

Priorizar Flashscore visual: confirmar ID, competição, temporada, equipes, data real e encerramento. Recuperar24valores inteiros não negativos:duas equipes × quatro mercados × três períodos. Excluir prorrogação/pênaltis. Registrar valor, fonte, URL, consulta e DIRETO/DERIVADO. Derivação exige fórmula e operandos com fontes; não rotular como leitura direta.

Conferir FT90=1T+2T por equipe/mercado e alvo<=finalizações. Ausências continuam null/PENDENTE ESTATÍSTICO; zero só com evidência. Havendo conflito de fonte/definição, preservar ambos e não homologar o campo até resolver. Apuração parcial pode usar células individualmente verificadas, mas a partida só entra na base quando24/24valores forem validados.

Apurar o total das equipes no mercado/período contra a linha original: Over real>linha; Under real<linha; igualdade em linha inteira VOID/push. Se houver regra específica de mercado incompatível, registrar divergência e não decidir silenciosamente. Não criar linhas quarter/asiáticas ou mercados inexistentes. Status:ACERTO,ERRO,ABSTER,N/D,VOID,ADIADO,PENDENTE ESTATÍSTICO,PENDENTE DOCUMENTAL,SIMULAÇÃO TARDIA. Taxa=A/(A+E); demais categorias fora do denominador e contabilizadas separadamente.

Múltiplas versões da apuração preservam histórico de correção. O agregado usa uma única revisão efetiva por célula, sem somar Elite ao convencional. A rotina rejeita duas linhas canônicas para mesma partida/mercado/período.

## Disponibilidade e apostas

A=mesma linha teórica disponível comprovada;B=linha diferente;C=não comprovada;D=mercado comprovadamente indisponível. Guardar casa, período/lado, linhas, odd, data/consulta e evidência original; delta=oferecida−prevista. Comprovação de disponibilidade pré-jogo exige cotação anterior ao início; consulta posterior não prova oferta anterior. Não substituir linha prevista pela oferecida.

Não executar apostas. Odds ausentes não invalidam avaliação estatística. Não inferir aposta de OBSERVAR. Registros financeiros reais ficam separados e só permitem ROI com comprovantes completos; nenhum ROI será inferido da taxa de acerto.

## Base experimental

Partir do snapshot6013 e reconciliar versões posteriores já publicadas. Incremental diário só contém IDs novos, identidade resolvida e estatísticas completas. Comparar ID e chave composta (data/liga/equipes), preservando temporada/fase e texto original; aliases conhecidos em campo separado, sem mudar fontes. Mesmo ID conflitante é rejeitado para revisão, nunca substituído automaticamente.

Usar as55colunas na ordem original. A integração deve manter todos os bytes da base anterior como prefixo, validar dados/datas/somas e produzir novo arquivo exclusivo, recibo antes/depois e manifesto. Datas futuras ou material incompleto não entram. Não reordenar/regravar a base original, não promover para Android/produção. Dias sem inclusão registram0incorporações, mas não geram partidas fictícias. Recebimento de fonte não prova vintage histórico da base de uma previsão anterior.

## Métricas, cobertura e testes congelados

Taxa e Wilson95% por grupo quando A+E>0; sem observações, taxa/IC N/D. Informar sinais/partidas totais e avaliados, todas as exclusões e a amostra por partidas distintas:<30pequena;30–99limitada;100–299intermediária;>=300ampla. Percentuais elevados com poucos jogos não provam superioridade.

Cobertura de seleção=sinais originais emitidos/(12×partidas da agenda oficial). Taxa de abstenção=ABSTER/(12×agenda). Células sem matriz não viram abstenção. Cobertura de apuração=(A+E+VOID)/sinais emitidos. Agenda não confirmada implica cobertura N/D; não presumir ausência de jogos. Em segmentos sem lado selecionado, ABSTER não é arbitrariamente atribuído a Over/Under. Mostrar denominadores e jogos/células não analisados.

Wilson é descritivo por sinal. IC ajustado reamostra **partidas**, carregando conjuntamente todos os sinais do jogo:2.000reamostragens diárias/semanais exploratórias,10.000no fechamento, semente20261223. Menos de10partidas:ICcluster N/D. O bootstrap por partida não elimina dependência entre jogos das mesmas equipes/ligas ou choques de uma data; comparar semanas/ligas e explicitar essa limitação.

Família fixa de5contrastes bilaterais em diferença de taxa grupo1−grupo0:

1. H1 primário:Over−Under ajustado em estratos comuns de liga,mercado,período,linha,frequência,método,origem e disponibilidade.
2. H2 primário:Elite−convencional ajustado nos mesmos campos, substituindo método por lado.
3. H3 secundário:frequência90/100−70/80, ajustado por liga,mercado,período,linha,lado,método,origem. Frequência original é proporção histórica, não probabilidade calibrada.
4. H4 secundário descritivo:Over−Under bruto, sem controle de composição.
5. H5 secundário descritivo:Elite−convencional bruto.

Estratos ajustados exigem>=5partidas em cada braço; análise confirmatória exige>=30partidas por braço total. Dados ausentes em chave de ajuste excluem aquele registro da comparação ajustada, sem excluir das taxas brutas. Suporte fixado antes do bootstrap, pesos iguais por estrato, nenhuma flexibilização pós-resultado. Origens diferentes não são forçadas a casar: se não houver suporte comparável, o contraste é N/D. Exigir>=9.500réplicas válidas. IC percentis2,5/97,5%; p bilateral bootstrap centrado conforme JSON; método aproximado, não teste exato.

Benjamini–Hochberg na família fixa de5contrastes; não estimáveis entram como p=1 apenas no cálculo, com resultado/p/q apresentados N/D. Reportar tamanho de efeito, IC, p e q; não declarar causalidade. Sensibilidade leave-one-match-out e por semana é exploratória:registrar todos os jogos influentes, não escolher exclusão que melhore acerto. Não fazer testes confirmatórios repetidos toda semana, nem interromper por resultado bom/ruim. Não selecionar linhas/filtros usando o conjunto final.

Rankings por lado,método,liga,mercado,período,linha/frequência e todos os cruzamentos pedidos; ordenar por taxa e também por limite inferiorWilson. Incluir n,partidas,intervalos,status/cobertura e origem. Combinações não observadas são N/D, não0%. Gráficos horizontais verdes/vermelhos,linha50%,IC,n; mapas com legenda e insuficiência explícita. O ranking não autoriza alteração operacional.

## Calendário e conclusão

Dias23/12–21/01 devem todos ser contabilizados. Estados iniciais AGUARDANDO não são dias sem jogos. Só registrar SEM_JOGOS_CONFIRMADO após verificação oficial do dia; falha de acesso/emissão vira lacuna documentada.

Semanas:23–29/12;30/12–05/01;06–12/01;13–19/01;complemento20–21/01. Publicar balanços a partir de30/12,06/01,13/01,20/01 e22/01. Se faltarem dados, parcial explicitamente identificada. Fechamento final após30dias e tratamento explícito das pendências materiais; não fabricar os20entregáveis finais no CP00 como se houvesse resultados.

Checkpoints CP00–CP09 constam do controle, com evidências e possibilidade de retomada. Agendamento ativo confirma tentativa futura, não sucesso garantido nem disponibilidade de fontes. Cada execução registra recibos e limites. O procedimento de retomada permite continuar sem depender dos arquivos temporários desta sessão.

Restrições:baseoriginal e previsões preservadas;sem alteração LV4/Elite/Radar/Android/produção, parâmetros, linhas, filtros, ligas ou659jogos pessoais;sem merge/deploy;sem odds/apostas/ROI inventados;bloqueio de recência mantido.
