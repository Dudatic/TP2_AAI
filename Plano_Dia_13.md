# TP2 — Domingo, 13 de dezembro de 2026

**Objetivo do dia:** reunir os dados, os mapas de calor e o texto técnico para o relatório. A avaliação usa a estratégia `visits` com as duas ordens do HMM, para manter a mesma regra de decisão enquanto se varia o filtro.

## 1. Divisão de trabalho e critérios de fecho

| Pessoa | Tarefa | Evidência a conferir |
|---|---|---|
| Duarte | Comparar a crença com sensores a 10%, 50% e 90% e preparar a explicação dos dois HMM. | Figura com três mapas à mesma escala. Para cada painel, indicar passo, sementes, leitura e probabilidade atribuída à célula real. Explicar o corredor e o reaparecimento do Blinky. |
| Colega | Correr o lote oficial e escrever a metodologia e a regra de fuga. | Dez partidas por combinação de ordem e precisão, com as mesmas sementes. Entregar os dados brutos, uma tabela com pontuação média e resultados, e uma decisão em que o HMM mudou a saída escolhida. |
| Ambos | Conferir as conclusões e preparar o material para o PDF. | Relacionar a comparação dos filtros em trajetória fixa com os resultados em partida. Indicar que a versão avaliada usa `visits` e identificar a ajuda de IA no relatório. |

## 2. Metodologia e reprodução

Foram definidas as precisões de **10%, 25%, 50%, 75% e 90%**, as sementes **10 a 19**, o limite de **1 000 passos** e o mapa oficial `maps/originalClassic-single-ghost.txt`, com Blinky. A política `visits` foi usada em ambas as ordens. A etiqueta `a20abca-dia12-local` identifica a cópia de trabalho do dia 12 sobre o commit `a20abca`. Inclui as alterações locais à estratégia e ao motor. O mesmo valor de semente fixa a fonte pseudoaleatória, mas trajetórias e leituras podem divergir quando os agentes tomam decisões diferentes.

A comparação tem 50 partidas por ordem. Cada precisão usa dez partidas iniciadas como denominador da pontuação média e da taxa de vitórias. Uma interrupção ao limite mantém a pontuação desse instante e é contabilizada numa coluna própria. Os cenários controlados de vitória e interrupção são externos às métricas.

Para repetir a partir da raiz, usa nomes de saída novos. As duas linhas seguintes geram apenas os dados das partidas oficiais nos ficheiros JSONL. Os resumos aparecem na consola.

```powershell
python -B -m testes.demonstrar_fuga --order 1 --policy visits --seeds 10 11 12 13 14 15 16 17 18 19 --sensor-accuracy 0.1 0.25 0.5 0.75 0.9 --max-steps 1000 --version a20abca-dia12-local --output testes/repeticao_ordem1.jsonl
python -B -m testes.demonstrar_fuga --order 2 --policy visits --seeds 10 11 12 13 14 15 16 17 18 19 --sensor-accuracy 0.1 0.25 0.5 0.75 0.9 --max-steps 1000 --version a20abca-dia12-local --output testes/repeticao_ordem2.jsonl
python -B -m testes.mapa_calor --step 30 --sensor-seed 10
```

## 3. Resultados da avaliação

Dados brutos em [avaliacao_ordem1.jsonl](testes/avaliacao_ordem1.jsonl) e [avaliacao_ordem2.jsonl](testes/avaliacao_ordem2.jsonl).

| Sensor | 1.ª ordem · pontos médios | Vitórias | Derrotas | Interrupções | 2.ª ordem · pontos médios | Vitórias | Derrotas | Interrupções |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 10% | 227,2 | 0/10 (0%) | 10 | 0 | 232,4 | 0/10 (0%) | 10 | 0 |
| 25% | 227,5 | 1/10 (10%) | 9 | 0 | 224,8 | 2/10 (20%) | 8 | 0 |
| 50% | 236,1 | 1/10 (10%) | 9 | 0 | 245,9 | 8/10 (80%) | 2 | 0 |
| 75% | 247,4 | 6/10 (60%) | 4 | 0 | 249,0 | 10/10 (100%) | 0 | 0 |
| 90% | 239,7 | 6/10 (60%) | 4 | 0 | 246,7 | 9/10 (90%) | 1 | 0 |
| **Total** | **235,58** | **14/50 (28%)** | **36** | **0** | **239,76** | **29/50 (58%)** | **21** | **0** |

- Com a mesma estratégia, a 2.ª ordem venceu mais 15 partidas. A maior diferença ocorreu a 50%, com oito vitórias contra uma. A 10%, ambas terminaram as dez partidas em derrota.
- A 25%, a 2.ª ordem venceu mais uma partida, mas ficou com menos 2,7 pontos em média. A pontuação e a conclusão do mapa medem aspetos diferentes do comportamento.
- A 2.ª ordem obteve 10 vitórias a 75% e nove a 90%. Estes resultados referem-se a dez sementes por condição. As leituras são mais fiáveis com 90%, mas os percursos, as decisões e os resultados observados podem variar entre amostras finitas.
- As 100 partidas terminaram em vitória ou derrota antes do limite. Para cada ordem houve ainda uma vitória controlada e uma interrupção controlada, ambas fora das contagens.

## 4. Mapas de calor

![Três mapas de calor do mesmo instante para sensores a 10%, 50% e 90%](testes/mapa_calor_dia13.png)

A figura mostra o **passo 30** da trajetória gravada com semente **10**, usando a **2.ª ordem**. Para comparar as três precisões na mesma trajetória, as novas leituras são geradas com a mesma semente de sensor (**10**) e com sorteios partilhados. A escala vai de 0 a 1 em todos os painéis. A caixa amarela assinala a posição real, `(14, 12)`. O ponto azul assinala a leitura, `(3, 21)`, que foi incorreta nas três condições nesse passo.

| Precisão | Probabilidade na posição real | O que se observa |
|---:|---:|---|
| 10% | 12,76% | A massa está espalhada por mais células, embora a posição real tenha o valor mais alto. |
| 50% | 50,00% | As leituras anteriores e o modelo de movimento concentram a massa em duas células próximas. |
| 90% | 50,00% | Neste instante, as duas posições plausíveis continuam com massas praticamente iguais. |

Este exemplo mostra como a filtragem pode contrariar uma leitura isolada quando o movimento recente sustenta outras posições. Também mostra que uma precisão maior pode produzir a mesma crença num instante concreto. A figura usa uma trajetória fixa. Os resultados da secção anterior medem o comportamento do agente durante partidas completas ou limitadas a 1 000 passos.

## 5. Texto técnico para adaptar ao relatório

### Estado, transição e sensor

O estado oculto é a posição do Blinky no conjunto das 284 células válidas do mapa oficial. A 1.ª ordem usa uma distribuição por célula e distribui a probabilidade do próximo movimento uniformemente entre as saídas legais. A 2.ª ordem mantém uma distribuição sobre pares de células anterior e atual. A transição `(a, b) → (b, c)` exclui voltar imediatamente a `a` quando existe outra saída. Num beco permite o regresso. O primeiro movimento usa as saídas conhecidas para formar os primeiros pares, porque a direção anterior é desconhecida.

Com precisão `p`, a leitura da célula verdadeira tem probabilidade `p`. Cada uma das restantes `S − 1` células recebe `(1 − p)/(S − 1)`. O filtro começa com um prior uniforme e incorpora a primeira leitura antes de o fantasma se mover. Depois, prevê com o modelo de transição, multiplica pela verosimilhança da leitura e normaliza. Na 2.ª ordem, a verosimilhança depende da célula atual do par. A crença visível é obtida somando as massas dos pares por célula atual. A previsão de um passo aplica uma transição extra ao posterior sem incorporar uma nova leitura.

### Fuga, pastilhas e exploração

A adaptação reaproveita do TP1 a prioridade por pontos de pastilhas, a preferência por rotas com pastilhas de poder quando os pontos empatam e a ordem relativa frente, direita, esquerda, atrás. Para cada saída legal, a regra lê a crença atual e a previsão de um passo na célula de destino. Usa o maior dos dois valores como indicador de risco, com limiar de 0,5. Havendo saídas seguras, escolhe entre elas. Quando todas são perigosas, restringe a escolha às de menor risco. Com `visits`, um empate sem pastilhas visíveis favorece a célula menos visitada desde a última pastilha recolhida.

Na partida da 2.ª ordem com semente 10 e sensor a 50%, o registo do passo 511 mostra a decisão de fuga. A seleção baseada nas pastilhas apontava para a esquerda, mas o risco estimado nessa saída era praticamente 1. O agente escolheu a direita, cujo risco estimado era praticamente zero. No passo 525, a variante de visitas separou-se da referência num cruzamento sem pastilhas visíveis, escolhendo subir em vez de continuar à esquerda. O seguimento desse percurso está documentado no plano do dia 12.

### Validação do filtro e limitações

No corredor A–B–C, a 1.ª ordem prevê A e C com 50% cada quando toda a crença está em B. Na 2.ª ordem, o par `(A, B)` prevê C, o par `(C, B)` prevê A, e o par `(B, A)` permite voltar a B. No replay dos **mesmos 433 passos** a 50%, a probabilidade média na célula real atual subiu de **48,47% para 67,40%**. Em **432 previsões** de um passo, subiu de **22,77% para 58,90%**. A vantagem é específica desta trajetória. No passo 212, a 1.ª ordem deu aproximadamente 49,79% à posição real seguinte e a 2.ª ordem deu uma probabilidade praticamente nula.

O modelo de transição da 2.ª ordem aproxima a direção anterior do Blinky pelas duas últimas células. O Blinky também reage à posição do Pac-Man, uma dependência ausente do modelo. O reaparecimento viola a hipótese de movimentos entre células adjacentes. No passo 124 da trajetória, o Blinky saltou 20 células de distância Manhattan durante um reaparecimento. A previsão anterior dos dois filtros atribuía massa praticamente nula à célula de chegada. A regra de fuga aproxima ainda o risco pelo maior de duas probabilidades marginais. As duas fases de movimento podem estar relacionadas, pelo que o valor serve como regra de decisão.

## 6. Fecho

- [x] Figura comparável a 10%, 50% e 90% com sementes, passo e leitura documentados.
- [x] Texto técnico, regra de fuga e metodologia preparados para o relatório.
- [x] Confirmar 50 partidas por ordem, sem repetir ou omitir nenhuma semente por precisão.
- [x] Conferir tabela e análise face aos dois ficheiros de resultados.

Na revisão do relatório, explicitar a assistência de IA na implementação, validação e preparação do texto, conforme o enunciado. A montagem e revisão do PDF final ficam para o dia 14.
