# TP2 — Domingo, 13 de dezembro de 2026

**Objetivo do dia.** Fechar a análise dos dois HMM e preparar a comparação dos nove agentes do TP1 com as perceções do TP2. A avaliação já concluída com a estratégia `visits` serve de referência para o efeito da ordem do filtro.

## 1. Divisão de trabalho e critérios de fecho

| Pessoa | Tarefa | Evidência a conferir |
|---|---|---|
| Duarte | **Concluído.** Validar os dois HMM, comparar as crenças a 10%, 50% e 90% de precisão e preparar a secção do relatório. | Replay dos mesmos 433 passos, figura com escala comum e [secção do modelo](relatorio/Modelo_HMM.md). |
| Neves | **Por fazer.** Integrar os modelos 1 a 9 do TP1, adaptar as perceções de fantasma ao TP2 e avaliar os nove na grelha interna. Dar prioridade à grelha do enunciado para os modelos que forem ao relatório, reutilizando partidas coincidentes. | Nove modelos selecionáveis, testes da adaptação, dados brutos e um Markdown com os resultados de todos os modelos. |
| Ambos | Rever o desempenho e integrar os resultados no PDF. | Identificar qual foi a política em cada experiência e separar a comparação das ordens do HMM da comparação dos agentes do TP1. |

### Trabalho já feito na parte do Duarte

- [x] Reproduzir a trajetória e a comparação dos dois filtros sobre a mesma sequência de leituras. Em 432 previsões, a probabilidade média na posição real seguinte foi de 22,77% com a 1.ª ordem e 58,90% com a 2.ª.
- [x] Preparar os mapas de calor com a 2.ª ordem para 10%, 50% e 90% de **precisão** e explicar o caso de uma leitura errada no mesmo passo.
- [x] Preparar a secção técnica para o relatório, com estados, transições, atualização bayesiana, previsão, teste do corredor e limitação no reaparecimento do Blinky.
- [x] Confirmar a referência em jogo com `visits`. Foram 100 partidas, com 14 vitórias na 1.ª ordem e 29 na 2.ª. Estes números correspondem à política `visits`.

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

**Secção do Duarte pronta para integrar:** [Modelo_HMM.md](relatorio/Modelo_HMM.md), com a formulação dos filtros, a legenda da figura e a análise dos casos do corredor, da leitura errada e do reaparecimento.

### Estado, transição e sensor

O estado oculto é a posição do Blinky no conjunto das 284 células válidas do mapa oficial. A 1.ª ordem usa uma distribuição por célula e distribui a probabilidade do próximo movimento uniformemente entre as saídas legais. A 2.ª ordem mantém uma distribuição sobre pares de células anterior e atual. A transição `(a, b) → (b, c)` exclui voltar imediatamente a `a` quando existe outra saída. Num beco permite o regresso. O primeiro movimento usa as saídas conhecidas para formar os primeiros pares, porque a direção anterior é desconhecida.

Com precisão `p`, a leitura da célula verdadeira tem probabilidade `p`. Cada uma das restantes `S − 1` células recebe `(1 − p)/(S − 1)`. O filtro começa com um prior uniforme e incorpora a primeira leitura antes de o fantasma se mover. Depois, prevê com o modelo de transição, multiplica pela verosimilhança da leitura e normaliza. Na 2.ª ordem, a verosimilhança depende da célula atual do par. A crença visível é obtida somando as massas dos pares por célula atual. A previsão de um passo aplica uma transição extra ao posterior sem incorporar uma nova leitura.

### Fuga, pastilhas e exploração

A adaptação reaproveita do TP1 a prioridade por pontos de pastilhas, a preferência por rotas com pastilhas de poder quando os pontos empatam e a ordem relativa frente, direita, esquerda, atrás. Para cada saída legal, a regra lê a crença atual e a previsão de um passo na célula de destino. Usa o maior dos dois valores como indicador de risco, com limiar de 0,5. Havendo saídas seguras, escolhe entre elas. Quando todas são perigosas, restringe a escolha às de menor risco. Com `visits`, um empate sem pastilhas visíveis favorece a célula menos visitada desde a última pastilha recolhida.

Na partida da 2.ª ordem com semente 10 e sensor a 50%, o registo do passo 511 mostra a decisão de fuga. A seleção baseada nas pastilhas apontava para a esquerda, mas o risco estimado nessa saída era praticamente 1. O agente escolheu a direita, cujo risco estimado era praticamente zero. No passo 525, a variante de visitas separou-se da referência num cruzamento sem pastilhas visíveis, escolhendo subir em vez de continuar à esquerda. O seguimento desse percurso está documentado no plano do dia 12.

### Validação do filtro e limitações

No corredor A–B–C, a 1.ª ordem prevê A e C com 50% cada quando toda a crença está em B. Na 2.ª ordem, o par `(A, B)` prevê C, o par `(C, B)` prevê A, e o par `(B, A)` permite voltar a B. No replay dos **mesmos 433 passos** a 50%, a probabilidade média na célula real atual subiu de **48,47% para 67,40%**. Em **432 previsões** de um passo, subiu de **22,77% para 58,90%**. A vantagem é específica desta trajetória. No passo 212, a 1.ª ordem deu aproximadamente 49,79% à posição real seguinte e a 2.ª ordem deu uma probabilidade praticamente nula.

O modelo de transição da 2.ª ordem aproxima a direção anterior do Blinky pelas duas últimas células. O Blinky também reage à posição do Pac-Man, uma dependência ausente do modelo. O reaparecimento viola a hipótese de movimentos entre células adjacentes. No passo 124 da trajetória, o Blinky saltou 20 células de distância Manhattan durante um reaparecimento. A previsão anterior dos dois filtros atribuía massa praticamente nula à célula de chegada. A regra de fuga aproxima ainda o risco pelo maior de duas probabilidades marginais. As duas fases de movimento podem estar relacionadas, pelo que o valor serve como regra de decisão.

## 6. Neves — integrar e avaliar todos os agentes do TP1

### 6.1. Recuperar os modelos e adaptar as perceções

1. Partir de [agents_tp1.py](agents_tp1.py), cópia verificada do [ficheiro original do TP1](https://github.com/Dudatic/TP1-AAI/blob/main/agents.py). O ficheiro inclui as nove políticas, a tabela `PACMAN_MODELS` e outros agentes do projeto anterior. Usar as políticas do Pac-Man e os auxiliares de que precisam, mantendo o motor e o Blinky do TP2.
2. Tornar os **modelos 1 a 9 selecionáveis** no jogo e no comando de avaliação. Verificar que o seletor chama o modelo indicado. Manter as regras de decisão, a memória de cada modelo e as prioridades de pastilhas conforme o TP1.
3. Atualizar o HMM uma vez por jogada e passar as perceções adaptadas ao agente selecionado. Usar `belief` e `prediction` pela ordem de `valid_positions`. A posição real do Blinky fica reservada ao sensor e à validação.
4. Confirmar o contrato das perceções antigas. As deteções direcionais precisam de devolver um booleano e respeitar o alcance e as paredes. A perceção de distância precisa de devolver uma distância em células ou `None`. Converter frente, direita, esquerda e atrás a partir do rumo do Pac-Man. Definir e documentar uma regra única para converter a massa probabilística de cada zona para estes dois formatos, com o mesmo limiar para todos os modelos durante o lote. Preservar o tratamento do fantasma assustado nos modelos que dele dependem.
5. Testar com crenças artificiais antes do lote. Verificar risco atual e previsto à esquerda e à direita, massa depois de uma parede, fantasma próximo versus distante, único movimento legal e uma jogada em que a memória do modelo 9 altera a escolha. Fazer uma partida curta por modelo e confirmar o número do agente no registo. O módulo original é uma referência até esta integração estar feita.

### 6.2. Correr as duas grelhas sem repetir partidas

O parâmetro do TP2 recebe a **precisão**, isto é, a probabilidade de a leitura estar certa. Para pedir um erro `e`, passar `1 − e` ao sensor.

| Erro pedido | Precisão a passar ao programa |
|---:|---:|
| 10% | `0.90` |
| 30% | `0.70` |
| 50% | `0.50` |
| 70% | `0.30` |
| 90% | `0.10` |

1. Começar com o HMM de **2.ª ordem** fixo para todos os modelos. Usar o mapa oficial de um fantasma, Blinky, as sementes 10 a 19 e o mesmo limite de 1 000 passos. Assim, a comparação mede diferenças entre as políticas com o mesmo filtro. Se avaliarem a 1.ª ordem também, guardar um lote separado.
2. Adaptar o comando de avaliação em `testes/demonstrar_fuga.py` para aceitar o número do modelo. Para os modelos que vão ao relatório, priorizar a grelha do enunciado: **10%, 25%, 50%, 75% e 90% de acerto** (`0.10`, `0.25`, `0.50`, `0.75`, `0.90`). Manter a grelha interna da tabela acima para os nove modelos: **10%, 30%, 50%, 70% e 90% de acerto**, depois de converter o erro. Fazer pelo menos dez partidas por combinação na grelha formal e dez por combinação na interna, com as sementes 10 a 19 no lote comum.
   - As grelhas coincidem em **10%, 50% e 90% de acerto**. Reutilizar os mesmos registos quando modelo, versão, mapa, fantasma, ordem do HMM, regra de perceção, sementes e limite de passos forem iguais. Se já houver partidas válidas nessas condições, correr apenas as combinações ou sementes em falta.
   - A grelha interna continua a cobrir **45 combinações e 450 partidas**. Cada modelo que também entre no relatório acrescenta só **20 partidas** (25% e 75% de acerto). Se os nove precisarem das duas grelhas, correr uma vez **10%, 25%, 30%, 50%, 70%, 75% e 90% de acerto** para cada modelo: **630 partidas únicas**, não 900. Não é necessário correr a grelha formal para os nove se nem todos forem avaliados no relatório.
3. Guardar um registo por partida em `testes/`, com o modelo, a ordem, a versão do código, a semente, o erro, a precisão, a pontuação, os passos e o resultado. Manter as interrupções identificadas em separado.

### 6.3. Reunir os resultados num Markdown

Criar `testes/Resultados_Modelos_TP1.md`. Incluir os comandos usados e uma tabela que cubra as 45 combinações, com **pontuação média, vitórias, derrotas e interrupções**. Calcular a taxa de vitórias sobre as dez partidas iniciadas e indicar esse denominador. Ligar os dados brutos no fim da metodologia.

Na análise, indicar qual dos nove agentes se saiu melhor em cada taxa de erro e comentar os casos de **70% e 90% de erro**. Comparar pontuação e vitórias em conjunto e explicar pelo menos uma decisão observada em jogo. Identificar a regra que converteu a crença e a previsão nas perceções usadas pelo TP1.

Gerar a tabela interna por **taxa de erro** e a tabela formal por **taxa de acerto**, filtrando os mesmos registos quando a configuração coincidir. Confirmar que cada modelo avaliado no relatório tem os cinco níveis formais, incluindo 25% e 75%. Os resultados de `visits` são uma referência separada e não contam como partidas dos modelos adaptados.

## 7. Fecho

- [x] Figura comparável a 10%, 50% e 90% com sementes, passo e leitura documentados.
- [x] Texto técnico, regra de fuga e metodologia preparados para o relatório.
- [x] Confirmar 50 partidas por ordem, sem repetir ou omitir nenhuma semente por precisão.
- [x] Conferir tabela e análise face aos dois ficheiros de resultados.
- [ ] Adaptar e testar as perceções dos nove modelos do TP1.
- [ ] Confirmar a cobertura das 450 partidas da grelha interna e dos níveis obrigatórios para os modelos do relatório, sem repetir partidas partilhadas, e guardar o Markdown com os resultados.

Na revisão do relatório, explicitar a assistência de IA na implementação, validação e preparação do texto, conforme o enunciado. A montagem e revisão do PDF final ficam para o dia 14.
