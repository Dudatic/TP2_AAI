# Projeto 2 — plano de implementação para duas pessoas

**Arranque:** quinta-feira, 10 de dezembro de 2026  
**Entrega:** terça-feira, 15 de dezembro de 2026, no InforEstudante. O enunciado indica o dia. Confirmem a hora no portal no arranque.  
**Entregáveis:** código modificado e relatório de até 10 páginas.

## O que vão construir

Um Pac-Man reativo que recolhe pastilhas e usa um Modelo Oculto de Markov (HMM) para estimar a posição de um único fantasma, o Blinky. O filtro combina a estimativa anterior com uma nova leitura ruidosa a cada passo. A abordagem corresponde à pista sobre Markov e às três funções pedidas pelo enunciado. “Segunda cena de Markov” fica interpretado como HMM e filtragem bayesiana. Se nas aulas o professor também especificou uma variante concreta para a transição, confirmem essa parte entre os dois no arranque. O enunciado representa os estados por células válidas.

Do TP1, recuperem do vosso código as regras de pastilhas, paredes, ações e desempate que já funcionavam. Refaçam as perceções de perigo com base no vetor de crença. O PDF do TP1 descreve o agente reativo e a estrutura do motor. O código final do vosso TP1 terá de vir da vossa cópia.

## Divisão e contrato para começar em paralelo

| Pessoa | Responsabilidade | Resultado para integrar |
|---|---|---|
| A | HMM em `agents.py` e validação numérica. Escrever a secção do relatório sobre estados, sensor, transições e filtro. | `pacmanHMM` inicializa o modelo e atualiza `model['belief']` antes de chamar a política. |
| B | Adaptar as regras do TP1 e preparar as experiências em `pacman.py`. Escrever perceções, regras e metodologia experimental. | Política proposta `choose_reactive_direction(game_state, belief)`, desenvolvida inicialmente com crenças artificiais. Devolve uma direção válida. |
| Ambos | Integração, análise, revisão do relatório e validação do pacote de entrega. | Uma versão executável e resultados que ambos consigam explicar. |

Contrato acordado na primeira reunião. A entrada da política é uma crença posterior 1D de comprimento `len(game_state['valid_positions'])`. O índice `i` representa `valid_positions[i]`, que guarda `(x, y)`. A política recebe o estado para ver Pac-Man, pastilhas e paredes. O sensor é a fonte de informação sobre a posição do fantasma. As coordenadas reais podem ser registadas separadamente para diagnóstico. A liga a função de B no fim de `pacmanHMM`. Usem `get_valid_directions` e a assinatura atual de `set_pacman_direction` se reutilizarem esse auxiliar.

## Pessoa A — ordem de implementação

1. **Sensor.** Em `calculate_observation_probability(valid_positions, s, o, true_prob)`, usar `p` quando `s == o` e `(1-p)/(N-1)` nas outras células válidas. A leitura errada é uniforme entre as restantes células. Guardar a matriz com a convenção `E[s, o]`.
2. **Transições.** Usar `T[i, j]` para a probabilidade da célula `i` para a célula `j`. Primeira versão: distribuição uniforme pelos vizinhos cardinais válidos segundo o motor. Uma célula isolada mantém toda a massa nela própria. Construir com `get_valid_directions` e `compute_new_pos`. O auxiliar `get_neighbours` fornecido inclui diagonais. Documentar que a transição uniforme aproxima Blinky, que na prática persegue Pac-Man, normalmente evita inverter e pode reaparecer no ponto inicial. Só experimentar uma transição mais fiel depois da versão obrigatória estar a funcionar.
3. **Filtro.** Inicializar prior uniforme e construir as matrizes uma vez por jogo. Com a convenção acima, calcular `pred = belief @ T`, multiplicar por `E[:, observation]` e dividir pela soma. Guardar o vetor em `model['belief']`. O motor chama a política antes de mover Pac-Man e o fantasma nesse passo, pelo que a observação corrige a posição atual. Para massa zero numa configuração limite, documentar uma recuperação, por exemplo conservar a predição normalizada.
4. **Validação.** Confirmar linhas de T e E com soma 1, estados sem paredes, crença finita e não negativa com soma 1, e nenhuma transição diagonal. Teste manual: corredor A–B–C, prior uniforme, transição uniforme pelos vizinhos, sensor a 50% e observação A. A previsão é (1/6, 2/3, 1/6) e o posterior esperado é (2/7, 4/7, 1/7). Confirmar também que o mapa de calor usa a orientação `[y][x]`.

## Pessoa B — ordem de implementação

1. Em cada direção válida, calcular a célula de destino. Começar com duas perceções de perigo: probabilidade na célula de destino e massa total nas células cardinais adjacentes ao destino. Separar estes valores permite tratar colisão imediata e ameaça próxima. Quando o estado assustado estiver disponível pela perceção existente, baixar a prioridade de fuga e continuar a recolher pastilhas.
2. Começar por regras simples e determinísticas. Evitar destinos de alto risco havendo alternativas. Entre movimentos seguros, preferir uma pastilha imediatamente acessível, depois uma direção que aproxime da pastilha mais próxima pelo labirinto. Se houver empate, preferir manter a direção e aplicar uma ordem fixa. Se todas as opções forem perigosas, escolher a de menor risco. Se o agente ficar preso em ciclos, testar um desempate por visitas recentes. Registar o que mudou e o que observaram.
3. Testar com crenças artificiais: ameaça concentrada num corredor, crença quase uniforme, beco com única saída e pastilha atrás de uma parede. Testar também colisões após o movimento do fantasma. O motor resolve colisões antes de ativar o efeito da pastilha de poder recolhida nesse passo, pelo que entrar numa célula de risco com uma pastilha de poder continua a exigir cuidado.
4. Automatizar experiências no mapa `maps/originalClassic-single-ghost.txt`, com Blinky em perseguição e `random_walk` em modo assustado, como no TP2. Para vários jogos no mesmo processo, reinicializar Pygame antes de cada partida, pois `main` chama `pygame.quit()` no fim. Para lotes, testar `FPS=0` e `VISUALISE=False`. `main` devolve a pontuação e imprime “You won!” ou “Game Over!”. O runner pode recolher esse desfecho da saída para calcular vitórias. O score sozinho é insuficiente.

## Calendário

| Dia | Pessoa A | Pessoa B | Resultado do dia |
|---|---|---|---|
| **10 dez., qui.** | Fixar o contrato, implementar sensor e matrizes, validar o corredor. | Trazer regras do TP1, montar a política com crenças artificiais e iniciar runner. | As duas partes já podem ser testadas isoladamente. |
| **11 dez., sex.** | Fechar filtro, ligar à política e verificar mapa de calor. | Integrar política, confirmar direções legais e registo de pontuação e desfecho. | Um jogo completo com HMM a 50%, seguido de um lote curto. |
| **12 dez., sáb.** | Diagnosticar crenças em 10%, 50% e 90% e rever hipóteses de transição. | Investigar mortes precoces e ciclos. Comparar a primeira política com uma revisão pequena. | Escolher a versão final ou fixar a última correção. |
| **13 dez., dom.** | Recolher exemplos do mapa de calor e escrever a secção do HMM. | Correr o lote obrigatório e fechar a tabela de resultados. | Pelo menos 50 partidas completas por agente avaliado e evidência qualitativa. |
| **14 dez., seg.** | Rever modelo, fórmulas e limitações no relatório. | Fechar análise e reproduzir a entrega numa pasta limpa. | Código e relatório prontos para submissão. |
| **15 dez., ter.** | Confirmar anexos e rever a explicação do filtro para a defesa. | Submeter no InforEstudante com margem e guardar o comprovativo. | Submissão confirmada pelos dois. |

## Experiências e relatório

- Por cada agente HMM apresentado para avaliação, correr **pelo menos 10 partidas** para cada valor de `ghost_true_prob`: **0,10 / 0,25 / 0,50 / 0,75 / 0,90**. Usar as mesmas sementes entre variantes e registar versão, probabilidade, semente, pontuação e desfecho. Se houver um limite de passos para diagnosticar ciclos, registar jogos interrompidos à parte e explicar como foram tratados.
- Por condição, reportar pontuação média e taxa de sucesso (vitórias ÷ partidas), com o número de partidas. Guardar momentos comparáveis do mapa de calor para 10%, 50% e 90%. Explicar quando a crença segue o fantasma, quando dispersa e de que forma isso afeta as decisões. A transição aproximada e o reaparecimento do fantasma são hipóteses a verificar nos exemplos.
- Estrutura sugerida para o relatório: objetivo e reaproveitamento do TP1, HMM e filtro, perceções e regras, metodologia, resultados quantitativos e qualitativos, evolução do agente e limitações. Identificar apoio de IA e outras fontes utilizadas, conforme o enunciado.
- Extra só depois de fechar o obrigatório. Se houver disponibilidade, introduzir uma probabilidade independente de ouvir o fantasma. Num passo sem leitura, fica apenas a predição. Testar combinações das probabilidades de audição e de acerto indicadas no enunciado e comparar com o caso de audição em todos os passos.

## Ponto de partida verificado

O código fornecido arrancou em Python 3.11.9 com Pygame e NumPy. Uma partida sem interface, com semente 42 e precisão 50%, terminou com 39 pontos. Esse valor confirma que o simulador corre com o esqueleto atual, cuja política ainda é `random_walk` e cujo filtro está por implementar.

Fontes: Projeto 2, pp. 2–6; Projeto 1, pp. 4–8; `agents.py`, `pacman.py`, `pacman_perceptions.py` e `game_engine.py` fornecidos.
