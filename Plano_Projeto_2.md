# TP2 de Agentes — plano de 10 a 15 de dezembro

**Meta de equipa**  
Estimar a posição do Blinky a partir do sensor ruidoso, validar a previsão de 1.ª e 2.ª ordem e usar essa previsão para adaptar a fuga do agente do TP1.

**Entrega**  
Terça-feira, **15 de dezembro de 2026**, no InforEstudante. Confirmem hoje a hora no portal. Entregam o código modificado e um relatório de até 10 páginas. Fechem os dois na segunda-feira.

## Papéis e ordem de trabalho

| Pessoa | Responsabilidade | O que entrega à outra pessoa |
|---|---|---|
| **Duarte** | HMM de 1.ª ordem, HMM de 2.ª ordem, visualização e validação da estimativa. | Probabilidades por célula para a posição atual e para o próximo movimento. |
| **Colega** | Recuperar o vosso agente do TP1, preparar os testes e adaptar a perceção usada pela fuga. | Regra de fuga adaptada, registos das experiências e análise do desempenho. |
| **Ambos** | Integração, revisão do relatório e validação da entrega. | Código executável, resultados reproduzíveis e explicação para a defesa. |

O colega pode começar hoje pelo código do TP1 e pelos testes. A primeira partida com fuga baseada na previsão depende de o Duarte entregar os dois vetores e de o colega ter a regra pronta. Trabalhem em funções distintas para evitar sobrepor alterações no `agents.py`.

**Contrato a combinar hoje.** Ambos os vetores seguem a ordem de `game_state['valid_positions']` e somam 1. `model['belief'][i]` estima a posição atual do fantasma depois de incorporar a leitura e alimenta o mapa de calor disponível no motor. O vetor que propomos guardar em `model['prediction'][i]` estima onde o fantasma poderá estar após o próximo movimento, sem uma nova leitura. No modelo de 2.ª ordem, ambos os vetores são obtidos somando as probabilidades dos pares cujo último elemento é a célula `i`.

## Calendário geral

| Dia | Duarte | Colega | Resultado esperado |
|---|---|---|---|
| **Qui. 10** | Filtro de 1.ª ordem e mapa de calor. | Localizar regra de fuga do TP1 e preparar cenários de teste e registos. | Mapa de calor reage ao sensor com Pac-Man em `random_walk`. |
| **Sex. 11** | Implementar 2.ª ordem e prever um movimento à frente. | Adaptar a perceção de perigo e testá-la com vetores artificiais. | As duas partes passam os testes isolados. |
| **Sáb. 12** | Comparar 1.ª e 2.ª ordem com as mesmas leituras. | Integrar a regra de fuga e diagnosticar decisões. | Primeiras partidas completas e versão escolhida. |
| **Dom. 13** | Recolher exemplos do filtro e escrever a secção do HMM. | Correr o lote obrigatório e fechar a tabela de resultados. | Dados brutos, métricas e exemplos para o relatório. |
| **Seg. 14** | Escrever e rever a análise técnica. | Reproduzir a execução e preparar o pacote. | Código e relatório fechados. |
| **Ter. 15** | Conferir o relatório e anexos. | Submeter e guardar o comprovativo. | Entrega confirmada no portal. |

## Quinta-feira, 10 — pôr a estimativa de 1.ª ordem a funcionar

**Primeiros 15 minutos, juntos**

1. Confirmem a hora de entrega, abram o TP2 e tenham à mão a vossa versão final do TP1.
2. Corram uma partida do código-base e fixem o contrato dos vetores. Confirmem que `VISUALISE = True` e que `pacman.py` chama `pacmanHMM`.

**Duarte**

1. Em `calculate_observation_probability`, usa `p` se a célula observada coincide com o estado e `(1-p)/(S-1)` em cada uma das outras células válidas, com `S` igual ao número de células válidas.
2. Constrói a transição de 1.ª ordem com as quatro direções legais. Divide a massa pelos vizinhos disponíveis e confirma que cada linha soma 1. Usa as direções do motor, pois `get_neighbours` inclui diagonais.
3. No filtro, projeta a distribuição anterior, multiplica pela verosimilhança da leitura e normaliza. Para o teste manual, considera uma transição já ocorrida. No corredor A–B–C, com prior uniforme, sensor a 50% e observação A, espera `(2/7, 4/7, 1/7)`. Na primeira chamada do jogo, alinha o prior com o instante da primeira observação. O motor chama a política antes de o fantasma se mover.
4. Guarda o posterior em `model['belief']`, corre um jogo a 50% e verifica que o mapa de calor muda de passo para passo.

**Colega**

1. Abre o TP1 e identifica as funções de movimento, pastilhas e desempate que o agente já usa. Anota a função ou condição que ativa a fuga, o seu alcance e como trata paredes.
2. Prepara dois cenários de teste para essa regra. No primeiro, concentra o risco numa saída de um cruzamento. No segundo, troca o risco para a outra saída e regista a decisão esperada em cada caso.
3. Começa a preparar a execução dos testes. Regista a versão, a semente, a precisão do sensor, o score e o resultado. O motor devolve o score e indica a vitória ou derrota na saída.

**Fecho:** Duarte demonstra o filtro e o mapa de calor. O colega mostra onde ligar a crença ao TP1 e descreve os dois testes.

## Sexta-feira, 11 — acrescentar a 2.ª ordem e preparar a fuga

**Duarte**

1. Guarda probabilidades sobre pares de células `(anterior, atual)`. Constrói as transições legais `(a, b) → (b, c)`. Para a primeira versão, distribui a massa pelas saídas permitidas e exclui regressar a `a` quando há alternativa. Num beco permite o regresso.
2. Trata a inicialização sem direção conhecida. Corrige os pares com a verosimilhança da última célula e soma as probabilidades por célula para alimentar o mapa. Documenta que o modelo aproxima o Blinky e que o reaparecimento pode quebrar a continuidade das posições.
3. A partir do posterior, aplica uma transição extra para obter `prediction`. Testa A–B–C: vindo de A para B, prevê C; vindo de C para B, prevê A. Confirma que o posterior e a previsão somam 1.

**Colega**

1. Adapta a perceção de perigo escolhida no TP1. Para cada saída legal, consulta o risco na célula de destino antes e depois do movimento do fantasma. Começa com casos em que os dois riscos apontam para a mesma saída perigosa.
2. Alimenta a função com os dois vetores artificiais preparados ontem. Confirma a troca de direção quando o risco troca de lado. Testa ainda uma única saída num beco e baixo risco nas duas saídas, situação em que voltam a aplicar-se as prioridades de pastilhas do TP1.
3. Confirma que o registo distingue vitórias e derrotas e que várias partidas correm em sequência. O motor chama `pygame.quit()` no fim de cada jogo, por isso valida a reinicialização de Pygame antes de repetir.

**Fecho:** há uma previsão que distingue os dois sentidos do corredor e uma regra do TP1 que reage aos vetores artificiais.

## Sábado, 12 — comparar os modelos e integrar o agente

**Duarte**

1. Regista uma trajetória curta com o Pac-Man em `random_walk`: passo, leitura do sensor e posição real do fantasma no instante da leitura. Usa a posição real apenas para avaliar. Compara os dois filtros sobre a mesma sequência.
2. Mede a probabilidade média atribuída à célula real. Para avaliar a previsão de um passo, compara-a com a posição real do passo seguinte. Inspeciona pelo menos um corredor e um cruzamento. Guarda as sementes e anota casos de reaparecimento.
3. Documenta o que a 2.ª ordem mudou e onde acertou ou falhou. Ordens acima de 2 ficam como experiência opcional se houver um padrão que exija mais histórico e tempo depois dos testes obrigatórios.

**Colega**

1. Liga a regra ao agente do TP1 através do contrato. Confirma que o risco estimado influencia a fuga e que as restantes regras continuam a recolher pastilhas.
2. Corre uma partida visual e um lote curto a 50% no mapa oficial de um fantasma. Se houver mortes precoces ou ciclos, reproduz o caso pela semente e verifica se o erro veio da estimativa ou da escolha de direção.
3. Se houver uma correção evidente, muda uma regra de cada vez e repete os mesmos casos. Prepara a versão para o lote de domingo.

**Fecho em conjunto:** fixem a versão a avaliar e os parâmetros. Se houver atraso, mantenham a adaptação de fuga mais simples que funcione e protejam o lote de domingo.

## Domingo, 13 — produzir resultados para o relatório

**Duarte**

1. Recolhe exemplos do mapa de calor a 10%, 50% e 90%. Para cada exemplo anota semente, passo, probabilidade do sensor e o que a crença ajuda a explicar.
2. Escreve modelo de estados, transições, sensor, filtragem, previsão e limitações. Inclui os testes do corredor e o que observaram ao comparar 1.ª e 2.ª ordem.

**Colega**

1. No mapa `maps/originalClassic-single-ghost.txt`, corre **pelo menos 10 partidas a cada precisão**: 10%, 25%, 50%, 75% e 90%. São **50 partidas por agente HMM apresentado para avaliação**. Se integrarem e apresentarem dois agentes, são 50 por cada um. Usem a configuração de fantasmas do TP2.
2. Guarda os dados brutos e calcula a pontuação média e a taxa de vitórias por condição. Mantém as sementes iguais entre variantes. Assinala partidas interrompidas, caso existam, e documenta como foram tratadas.
3. Escreve a metodologia, a regra reaproveitada do TP1 e como a previsão passou a afetar a fuga.

**Fecho:** tabela completa, exemplos visuais e texto suficiente para explicar a evolução do agente e o efeito do ruído.

## Segunda-feira, 14 — fechar relatório e entrega

**Duarte**

1. Junta as secções e cruza as conclusões com os dados brutos. Explica uma limitação concreta do modelo e uma decisão observada em jogo.
2. Confirma o limite de 10 páginas e identifica a utilização de IA e as fontes externas, conforme o enunciado.

**Colega**

1. Executa a versão final numa pasta limpa com os mapas, imagens e dependências. Testa uma partida normal e a execução em lote.
2. Prepara o código a enviar e confirma que corresponde à versão usada nas experiências. Confere o PDF e os ficheiros com o Duarte.

**Fecho:** os dois conseguem explicar o filtro, a regra de fuga e como os resultados foram obtidos. Se sobrar tempo após fechar o obrigatório, considerem o extra de audição intermitente.

## Terça-feira, 15 — submeter

**Duarte:** abre os ficheiros finais, confere o relatório e confirma com o colega quais são os anexos certos.  
**Colega:** submete no InforEstudante com margem face à hora do portal e guarda o comprovativo.  
**Fecho:** ambos verificam que o código e o relatório aparecem na submissão.

## Experiência futura — HMM de ordem superior

- [ ] Depois de fechar os testes obrigatórios, experimentar a **3.ª ordem**. Usar as três posições mais recentes do Blinky para prever o próximo movimento. Se houver evidência de que mais histórico ajuda, experimentar uma ordem maior.
- [ ] Escolher um padrão em que as duas posições da 2.ª ordem sejam insuficientes para distinguir trajetórias. Definir que informação a posição adicional dá ao modelo e testar se muda a previsão no sentido esperado.
- [ ] Comparar com a 2.ª ordem usando as mesmas trajetórias e leituras do sensor. Medir a probabilidade atribuída à posição real no próximo passo e o tempo de cálculo. Aumentar a ordem só se o ganho justificar o custo.

## Referências do trabalho

- Projeto 2, pp. 2–6. Configuração, avaliação e submissão.
- Projeto 1, pp. 4–8. Agente reativo, perceções, ações e regras a recuperar da vossa implementação.
- Aula 3, *Uncertain Knowledge and Reasoning with Temporal Dimension*, slides 9–11, 17–23 e 32–35. Ordem de Markov, filtragem, previsão e exemplo de localização em grelha. A ordem é o número de posições usadas pela transição. O horizonte é o número de passos previstos para a frente.

