# TP2 — Plano do dia 10 de dezembro de 2026

**Objetivo do dia:** o Duarte implementa o HMM de 1.ª ordem e confirma que o mapa de calor reage ao sensor. O colega identifica uma regra de fuga do vosso TP1 e prepara o teste para a ligar à crença. Podem avançar em paralelo depois de combinarem o formato do vetor.

## 0. Juntos — primeiros 10 minutos

1. Abram o `agents.py` do TP2 e a vossa implementação final do TP1.
2. Corram `python pacman.py` a partir da pasta do TP2. Confirmem que abre o mapa de um fantasma com `ghost_true_prob = 0.5` e `VISUALISE = True`.
3. Fixem o contrato. `model['belief'][i]` é a probabilidade de o fantasma estar agora na célula `game_state['valid_positions'][i]`. É um vetor unidimensional, com uma entrada por célula válida e soma 1.
4. Dividam os ficheiros. O Duarte edita as funções do HMM em `agents.py`. O colega trabalha numa cópia do agente do TP1 e num teste separado.

## 1. Duarte — implementar o filtro de 1.ª ordem

### 1.1. Modelo do sensor

1. Em `calculate_observation_probability(valid_positions, s, o, true_prob)`, trata `s` e `o` como índices na lista de posições válidas.
2. Se `s == o`, devolve `true_prob`. Caso contrário, devolve `(1 - true_prob) / (S - 1)`, com `S = len(valid_positions)`.
3. Em `pacmanHMM`, preenche `E[s, o]`. A linha representa a posição hipotética do fantasma e a coluna representa a leitura.
4. Testa com três células e sensor a 50%. A linha do estado A deve ser `(0.50, 0.25, 0.25)`. Todas as linhas de `E` devem somar 1.

### 1.2. Matriz de transição

1. Cria um mapeamento de `(x, y)` para o índice em `valid_positions`.
2. Para cada célula válida, usa `game_engine.get_valid_directions` para obter as saídas legais. O auxiliar `get_neighbours` fornecido inclui diagonais.
3. Usa `game_engine.compute_new_pos` para obter a célula de destino de cada saída. Se houver `d` saídas, atribui `1/d` a cada destino em `T[origem, destino]`.
4. Se uma célula não tiver saídas, atribui probabilidade 1 a permanecer nela.
5. Guarda `T` e `E` no modelo. São construídas uma vez por partida.
6. Testa no corredor A–B–C. A vai para B com probabilidade 1, B divide a massa igualmente por A e C, e C vai para B com probabilidade 1. Confirma que cada linha de `T` soma 1.

### 1.3. Atualização bayesiana

1. Em `bayesian_filter(observation, model)`, calcula `model['belief'] @ T` quando já houve um movimento entre leituras.
2. Multiplica, célula a célula, pela coluna `E[:, observation]`.
3. Divide pela soma e guarda o resultado em `model['belief']`.
4. Trata a primeira chamada à parte. O motor chama `pacmanHMM` antes de o fantasma se mover. Se o prior uniforme representa a posição inicial, aplica só a correção pela primeira leitura. A partir da segunda chamada, faz **previsão → correção → normalização**.

| Teste | Resultado esperado |
|---|---|
| Primeira observação A, prior uniforme em três células e sensor a 50% | `(1/2, 1/4, 1/4)` |
| Corredor A–B–C, prior uniforme, uma transição e depois observação A a 50% | `(2/7, 4/7, 1/7)` |

### 1.4. Ligação ao jogo

1. Em `pacmanHMM`, inicializa o modelo com um prior uniforme quando `pacman['model']` é `None`.
2. Usa a chamada ao sensor que já existe. Obtém uma leitura por passo e passa o índice ao filtro. Deixa `random_walk` controlar o Pac-Man durante este teste.
3. Corre `python pacman.py` a 50%. Confirma que a crença soma 1, que a região mais provável muda ao longo de vários passos e que o mapa de calor acompanha essas mudanças.
4. Se a cor for difícil de ver, imprime temporariamente a célula com maior probabilidade e o respetivo valor.

**Para a revisão:** guarda os resultados dos dois testes numéricos e uma captura, vídeo curto ou registo de alguns passos que mostre a crença a mudar.

## 2. Colega — preparar a adaptação da fuga do TP1

### 2.1. Localizar uma regra que já existe

1. Encontra a função do TP1 que escolhe a direção do Pac-Man.
2. Escolhe uma regra de fuga e anota o nome da função, a condição que a ativa e a ação que toma.
3. Segue a condição até à perceção que consulta a posição do fantasma. Anota quais as células que a perceção verifica, se para ao encontrar uma parede e se devolve um booleano ou outro valor.
4. Identifica uma regra de pastilhas para testar que, quando não há perigo relevante, o movimento segue a prioridade do TP1.

### 2.2. Implementar um teste isolado com crenças artificiais

Num ficheiro de teste separado, prepara um cruzamento com esquerda e direita legais. Usa a ordem de células acordada com o Duarte. Para simular a perceção, soma as probabilidades das células que a regra inspeciona. Se a regra esperar um booleano, usa **0,5 como limiar provisório do teste**. Mantém as pastilhas iguais entre os dois primeiros casos.

| Caso | Entrada | Resultado a verificar |
|---|---|---|
| Perigo à esquerda | Massa de 0,9 na zona à esquerda que a perceção verifica. | A perceção sinaliza perigo e ativa a regra correspondente. |
| Perigo à direita | Desloca os mesmos 0,9 para a direita. | A condição à esquerda deixa de disparar. Se existir a regra equivalente à direita, confirma que dispara. |
| Prioridade das pastilhas | Concentra a crença fora das zonas de fuga e põe uma pastilha numa saída. | A decisão segue a regra de pastilhas do TP1. |
| Parede | Se a regra exigir visibilidade, coloca a massa atrás de uma parede. | A perceção respeita o limite de visibilidade do TP1. |

Se for fácil chamar a regra real do TP1 no cenário, regista também a direção devolvida. Se o agente depender do motor antigo, testa o valor que chega à condição e assinala a chamada exata onde o vão ligar. Este teste usa a crença atual. A fuga baseada na previsão de um passo requer o vetor a produzir depois.

**Para a revisão:** guarda o nome e o excerto da regra escolhida, o teste com as crenças artificiais e, por caso, o resultado esperado e o obtido.

## 3. Checklist de fecho do dia

- [x] `agents.py` atualizado e resultados dos dois testes do corredor.
- [x] Crença a mudar durante uma partida com o sensor a 50%.
- [x] Regra real do TP1 identificada e ponto de integração anotado.
- [x] Testes de perigo à esquerda, perigo à direita, prioridade das pastilhas e parede.

**Próximo passo:** acrescentar Markov de 2.ª ordem e gerar a previsão de um movimento para a regra de fuga.

## Resultados de validação

| Teste do HMM | Esperado | Obtido |
|---|---|---|
| Primeira leitura em A, prior uniforme, sensor a 50% | `(1/2, 1/4, 1/4)` | `(0.5, 0.25, 0.25)` |
| Um movimento a partir do prior uniforme seguido de leitura em A | `(2/7, 4/7, 1/7)` | `(0.285714, 0.571429, 0.142857)` |

As linhas de `T` e `E` do corredor somaram 1. No mapa oficial, com a semente 10 e o sensor a 50%, o mapa de calor seguiu a crença. A soma manteve-se em 1 nos passos observados.

| Passo | Célula mais provável `(x, y)` | Probabilidade |
|---|---|---|
| 1 | `(25, 20)` | 50,00% |
| 2 | `(12, 10)` | 29,44% |
| 5 | `(17, 13)` | 97,66% |
| 7 | `(15, 13)` | 99,63% |
| 8 | `(16, 13)` | 50,16% |

### Regra do TP1 e ponto de integração

O agente selecionado no TP1 é o modelo 9, que chama `_model_6_choose_action`. A regra de perigo lateral inclui `(urgent_ghosts['left'], 'right')` e `(urgent_ghosts['right'], 'left')`. A direção tem de ser legal. Num cruzamento, uma saída segura com pastilhas tem precedência. Sem perigo, a escolha num cruzamento usa `_choose_relative_direction_by_score`. [Agente do TP1](https://github.com/Dudatic/TP1-AAI/blob/main/agents.py#L544-L710)

O ponto de integração é a construção de `ghost_distances` em `_model_6_choose_action`, na chamada `pacman_perceptions.ghost_distance_relative(game_state, relative)`. A perceção original percorre as células em linha até à primeira parede ou ao limite do mapa e devolve a distância ao fantasma normal visível mais próximo, ou `None`. O modelo considera a distância urgente até três células. O teste simula esse sinal de urgência somando a crença nas três primeiras células visíveis e aplicando o limiar provisório de 0,5. A posição correspondente a `belief[i]` vem de `valid_positions[i]`, pela mesma ordem do HMM. [Perceção do TP1](https://github.com/Dudatic/TP1-AAI/blob/main/pacman_perceptions.py#L346-L375)

Corre `python -B teste_fuga_crencas.py` para repetir os seis casos. As decisões e as condições de urgência lateral coincidiram com a regra original do TP1 nos cenários equivalentes com a posição real do fantasma conhecida.

| Caso | Esperado | Obtido |
|---|---|---|
| Perigo à esquerda com massa 0,9 | Direita | Direita |
| Perigo à direita com massa 0,9 | Esquerda | Esquerda |
| Sem perigo, pastilha à esquerda | Esquerda | Esquerda |
| Sem perigo, pastilha à direita | Direita | Direita |
| Perigo à esquerda e pastilha em frente | Em frente | Em frente |
| Massa 0,9 após uma parede à esquerda | Massa visível 0 e seguir em frente | Massa visível 0 e seguir em frente |

