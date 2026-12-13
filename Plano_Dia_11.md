# TP2 — Plano de sexta-feira, 11 de dezembro de 2026

**Objetivo do dia:** pôr o Pac-Man a usar a crença do HMM de 1.ª ordem para escolher para onde fugir e validar o HMM de 2.ª ordem num corredor. A fuga ligada ao jogo é a prioridade porque faz parte do enunciado. Antecipamos a primeira partida com fuga para hoje, de modo a testar o agente mesmo que a 2.ª ordem demore mais.

## 0. Juntos — primeiros 10 minutos

| Valor | Contrato |
|---|---|
| `model['belief'][i]` | Probabilidade de o fantasma estar agora em `game_state['valid_positions'][i]`, depois de incorporar a leitura do sensor. |
| `model['prediction'][i]` | Probabilidade de o fantasma estar nessa célula depois do próximo movimento, antes de receber outra leitura. |

1. **Confirmado nos dois modos.** Os vetores seguem a mesma ordem de células válidas, têm o mesmo comprimento e somam 1.
2. O Duarte trabalha no filtro em `agents.py`. O colega começa pela perceção em `pacman_perceptions.py` e pelos testes em `testes/teste_fuga_crencas.py`.
3. O Duarte fechou as alterações ao filtro. O colega fica responsável pela ligação final da fuga em `pacmanHMM`, imediatamente após a atualização do modelo. Pode desenvolver a perceção com vetores artificiais e usar os vetores do HMM quando ligar a decisão ao jogo.

## 1. Duarte — previsão de 1.ª ordem e filtro de 2.ª ordem

### 1.1. Entregar primeiro a previsão de 1.ª ordem

- [x] Reutilizar a conta de transição do filtro. Aplicar `T` ao posterior e guardar o resultado em `model['prediction']`.
- [x] Manter `model['belief']` como a distribuição atual. Confirmar que o mapa de calor continua a mostrar esse vetor.
- [x] No corredor A–B–C, pôr toda a crença em B. A previsão dá `(0.5, 0, 0.5)` e a crença atual continua a ser `(0, 1, 0)`.
- [x] Disponibilizar no projeto os dois vetores para o colega e registar o comando e o resultado do teste do corredor.

### 1.2. Implementar a 2.ª ordem à mão

- [x] Representar a crença por pares `(anterior, atual)`. Para cada par alcançável `(a, b)`, guardar as transições legais para `(b, c)`.
- [x] Excluir `c = a` quando houver outra saída. Num beco, permitir o regresso. Dividir a probabilidade pelas saídas que sobrarem. Usar listas, dicionários e ciclos.
- [x] Na primeira leitura, corrigir a crença inicial por célula. Para o primeiro movimento, repartir a massa pelas saídas legais para criar os pares. Nos passos seguintes, projetar os pares e corrigir com a probabilidade da leitura dada a célula atual de cada par.
- [x] Somar as probabilidades dos pares pela célula atual para obter `belief`. Aplicar uma transição extra aos pares e somar pela célula de chegada para obter `prediction`.
- [x] Manter a 1.ª ordem disponível para comparar. A 2.ª ordem distingue a direção anterior, mas o modelo continua a aproximar o Blinky, que também reage à posição do Pac-Man.

| Teste obrigatório | Resultado esperado |
|---|---|
| Corredor A–B–C, par `(A, B)` com massa 1 | Prevê C com probabilidade 1. |
| Mesmo corredor, par `(C, B)` com massa 1 | Prevê A com probabilidade 1. |
| Beco, par `(B, A)` com massa 1 | Prevê o regresso a B. |
| Primeira leitura e primeiro movimento | O filtro arranca sem direção anterior e cria os primeiros pares ao prever o movimento. |
| Vários passos com sensor a 50% | A distribuição dos pares, `belief` e `prediction` têm valores não negativos e somam 1, salvo arredondamento. |

**Entrega do Duarte:** código, comando para repetir os testes e resultados esperados e obtidos. O primeiro ponto de entrega é a previsão de 1.ª ordem.

### Validação e comandos

```powershell
python -B -m unittest -v testes.teste_hmm
python -B pacman.py --order 1
python -B pacman.py --order 2
```

Os seis testes passaram. No corredor, o par `(A, B)` previu C e o par `(C, B)` previu A, ambos com probabilidade 1. No beco, `(B, A)` previu o regresso a B. O arranque sem direção, a normalização com sensor a 50% e a recuperação de uma leitura incompatível com a previsão também passaram.

Com a semente 10 e o sensor a 50%, cada modo completou 10 partidas no mapa oficial com o Pac-Man em `random_walk`. Na execução sem janela, foram confirmados 2 899 passos por modo. Em todos, `belief` e `prediction` somaram 1, e o mapa de calor recebeu a crença atual.

Em `pacmanHMM`, os dois vetores ficam prontos imediatamente antes de `random_walk(pacman, game_state)`. É nessa chamada que o colega liga a decisão de fuga. O argumento `--order` escolhe o filtro para toda a partida e o valor por omissão é 1.

## 2. Colega — ligar a fuga ao jogo

### 2.1. Implementar a perceção e adaptar a decisão

- [x] Em `pacman_perceptions.py`, calcular a célula de destino de cada saída legal com `get_valid_directions` e `compute_new_pos` do motor.
- [x] Para cada destino, consultar o índice correspondente em `valid_positions` e obter as probabilidades em `belief` e `prediction`. Usar o maior dos dois valores como risco da saída e considerar a saída perigosa a partir de 0,5. Deixar os riscos acessíveis para diagnosticar decisões.
- [x] Adaptar a escolha do TP1 para preferir saídas seguras. Entre as seguras, respeitar a pontuação das pastilhas e o desempate do TP1. Se todas forem perigosas, escolher a de menor risco e aplicar o desempate em caso de igualdade. Num beco, devolver a única saída legal.
- [x] Ligar a decisão ao fim de `pacmanHMM`, depois de o filtro preencher os dois vetores. A função devolve a direção absoluta que o motor executa.
- [x] Confirmar que o cálculo de risco usa os vetores do HMM.

### 2.2. Testar a mesma função que corre no jogo

**Estado final:** os nove cenários chamam a função de fuga que corre no jogo. Passaram os casos de perigo só na crença atual, perigo só na previsão e escolha de pastilhas num cruzamento de três saídas.

Atualizar `testes/teste_fuga_crencas.py` para chamar a função usada por `pacmanHMM`. Cada caso deve verificar o risco por saída e a direção devolvida. Qualquer falha deve fazer o script terminar com um código de saída diferente de zero.

| Cenário | Resultado esperado |
|---|---|
| Risco alto à esquerda | Escolhe a direita se for segura. |
| Passar o risco para a direita, com as mesmas pastilhas | Escolhe a esquerda se for segura. |
| Risco baixo agora e previsão alta numa saída | Evita essa saída. Confirma que a decisão usa `prediction`. |
| Risco alto agora e previsão baixa numa saída | Evita essa saída. Confirma que a decisão usa `belief`. |
| Cruzamento seguro, alternar a melhor pastilha entre esquerda e direita | A decisão muda com a pastilha. |
| Beco ou parede numa direção | Escolhe uma saída legal. No beco, escolhe a única disponível. |
| Ambas as saídas perigosas | Escolhe a de menor risco. |

### 2.3. Demonstrar a fuga no jogo

- [x] Correr o mapa oficial com um fantasma e sensor a 50%. Na semente 11, passo registado como 516, as saídas legais eram `up` e `down`. O risco de `up` era 0,6333 e o de `down` era praticamente zero. A decisão de fuga mudou de `up` para `down`.
- [x] Correr duas partidas seguidas. As sementes 10 e 11 deram derrota e 218 pontos em ambas. Os cenários controlados confirmaram vitória e interrupção. O teste de fecho da janela confirmou que o resultado é `interrupted` sem executar outro passo.
- [x] Registar os comandos para repetir a validação. Usar `python -B -m testes.teste_fuga_crencas` para os testes e `python -B -m testes.demonstrar_fuga --seeds 10 11 --max-steps 2000` para as partidas e os cenários controlados.

**Entrega do colega:** a perceção e a decisão são chamadas durante o jogo, os testes passam pela mesma função e há um passo registado em que a crença alterou a direção.

## 3. Checklist de fecho

- [x] A 1.ª ordem publica `belief` e `prediction`. O mapa de calor mostra `belief`.
- [x] O agente usa os dois vetores durante uma partida. Há um exemplo em que o risco estimado alterou a escolha.
- [x] Os testes da fuga passam, incluindo perigo só na previsão e perigo só na crença atual.
- [x] A 2.ª ordem passa os testes do corredor, do beco e da normalização.
- [ ] Cada um consegue correr os testes do outro a partir dos comandos entregues.

**Próxima prioridade:** comparar as duas ordens com as mesmas leituras e diagnosticar o percurso repetido, conforme o [plano do dia 12](Plano_Dia_12.md).
