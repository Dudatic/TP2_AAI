# Resultados dos modelos do TP1

## Metodologia

Foram avaliados os modelos Pac-Man 1–9 no mapa oficial `maps/originalClassic-single-ghost.txt`, contra Blinky, com o HMM de 2.ª ordem, dez sementes (10–19) e limite de 1 000 passos. Cada combinação modelo/precisão tem dez partidas iniciadas. A pontuação média divide a soma das pontuações por dez, incluindo as partidas interrompidas; a taxa de vitórias também usa as dez partidas iniciadas como denominador. Derrotas e interrupções são contadas separadamente.

O sensor recebe **precisão**: a probabilidade de a leitura estar correta. A taxa de erro é `1 − precisão`. A grelha interna pede erros de 10%, 30%, 50%, 70% e 90%, equivalentes a precisões 0.90, 0.70, 0.50, 0.30 e 0.10. A grelha formal pede precisões 0.10, 0.25, 0.50, 0.75 e 0.90. A execução conjunta cobriu sete precisões únicas; os níveis 0.10, 0.50 e 0.90 são os mesmos registos nas duas tabelas. Cada combinação foi validada com dez sementes distintas, sem duplicados.

Comando usado a partir da pasta `TP2_AAI`:

```bash
python -B -m testes.demonstrar_fuga --policy tp1 --model 1 2 3 4 5 6 7 8 9 --order 2 --seeds 10 11 12 13 14 15 16 17 18 19 --sensor-accuracy 0.1 0.25 0.3 0.5 0.7 0.75 0.9 --max-steps 1000 --version dia13-tp1-hmm2-percepcoes-v1 --output testes/avaliacao_modelos_tp1_ordem2.jsonl
```

Dados brutos: [avaliacao_modelos_tp1_ordem2.jsonl](avaliacao_modelos_tp1_ordem2.jsonl). O conjunto tem 630 partidas: 158 vitórias, 287 derrotas e 185 interrupções por limite de passos. Os lotes anteriores de `visits` são uma referência separada e não entram nestas tabelas.

## Grelha interna por taxa de erro

Cada célula de vitórias mostra `vitórias/10` e a percentagem correspondente. A pontuação média inclui as dez partidas iniciadas.

### Erro do sensor: 10%

| Modelo | Pontuação média | Vitórias | Derrotas | Interrupções |
|---:|---:|---:|---:|---:|
| 1 | 126.6 | 0/10 (0%) | 1 | 9 |
| 2 | 228.8 | 0/10 (0%) | 2 | 8 |
| 3 | 254.2 | 6/10 (60%) | 2 | 2 |
| 4 | 254.2 | 6/10 (60%) | 2 | 2 |
| 5 | 228.8 | 0/10 (0%) | 2 | 8 |
| 6 | 252.7 | 5/10 (50%) | 2 | 3 |
| 7 | 248.3 | 1/10 (10%) | 2 | 7 |
| 8 | 249.9 | 0/10 (0%) | 0 | 10 |
| 9 | 254.0 | 5/10 (50%) | 0 | 5 |

### Erro do sensor: 30%

| Modelo | Pontuação média | Vitórias | Derrotas | Interrupções |
|---:|---:|---:|---:|---:|
| 1 | 124.6 | 0/10 (0%) | 2 | 8 |
| 2 | 231.3 | 0/10 (0%) | 4 | 6 |
| 3 | 254.4 | 5/10 (50%) | 4 | 1 |
| 4 | 253.1 | 4/10 (40%) | 5 | 1 |
| 5 | 231.3 | 0/10 (0%) | 4 | 6 |
| 6 | 255.8 | 5/10 (50%) | 4 | 1 |
| 7 | 250.1 | 1/10 (10%) | 4 | 5 |
| 8 | 255.0 | 4/10 (40%) | 4 | 2 |
| 9 | 255.0 | 4/10 (40%) | 4 | 2 |

### Erro do sensor: 50%

| Modelo | Pontuação média | Vitórias | Derrotas | Interrupções |
|---:|---:|---:|---:|---:|
| 1 | 125.9 | 0/10 (0%) | 5 | 5 |
| 2 | 222.8 | 1/10 (10%) | 7 | 2 |
| 3 | 243.8 | 7/10 (70%) | 1 | 2 |
| 4 | 243.8 | 7/10 (70%) | 1 | 2 |
| 5 | 235.7 | 2/10 (20%) | 6 | 2 |
| 6 | 243.2 | 6/10 (60%) | 1 | 3 |
| 7 | 237.8 | 1/10 (10%) | 1 | 8 |
| 8 | 241.2 | 5/10 (50%) | 3 | 2 |
| 9 | 242.4 | 7/10 (70%) | 3 | 0 |

### Erro do sensor: 70%

| Modelo | Pontuação média | Vitórias | Derrotas | Interrupções |
|---:|---:|---:|---:|---:|
| 1 | 117.7 | 0/10 (0%) | 4 | 6 |
| 2 | 173.4 | 1/10 (10%) | 8 | 1 |
| 3 | 207.7 | 3/10 (30%) | 6 | 1 |
| 4 | 207.7 | 3/10 (30%) | 6 | 1 |
| 5 | 198.6 | 2/10 (20%) | 6 | 2 |
| 6 | 207.5 | 3/10 (30%) | 6 | 1 |
| 7 | 207.6 | 2/10 (20%) | 6 | 2 |
| 8 | 210.4 | 4/10 (40%) | 6 | 0 |
| 9 | 210.4 | 4/10 (40%) | 6 | 0 |

### Erro do sensor: 90%

| Modelo | Pontuação média | Vitórias | Derrotas | Interrupções |
|---:|---:|---:|---:|---:|
| 1 | 73.4 | 0/10 (0%) | 10 | 0 |
| 2 | 130.3 | 0/10 (0%) | 9 | 1 |
| 3 | 131.9 | 0/10 (0%) | 10 | 0 |
| 4 | 131.9 | 0/10 (0%) | 10 | 0 |
| 5 | 130.3 | 0/10 (0%) | 9 | 1 |
| 6 | 146.5 | 1/10 (10%) | 9 | 0 |
| 7 | 144.7 | 0/10 (0%) | 9 | 1 |
| 8 | 143.1 | 0/10 (0%) | 9 | 1 |
| 9 | 143.7 | 1/10 (10%) | 9 | 0 |

## Grelha formal por taxa de acerto

Esta tabela usa a precisão do sensor diretamente. Os níveis 10%, 50% e 90% filtram as mesmas partidas da tabela interna.

### Acerto do sensor: 10%

| Modelo | Pontuação média | Vitórias | Derrotas | Interrupções |
|---:|---:|---:|---:|---:|
| 1 | 73.4 | 0/10 (0%) | 10 | 0 |
| 2 | 130.3 | 0/10 (0%) | 9 | 1 |
| 3 | 131.9 | 0/10 (0%) | 10 | 0 |
| 4 | 131.9 | 0/10 (0%) | 10 | 0 |
| 5 | 130.3 | 0/10 (0%) | 9 | 1 |
| 6 | 146.5 | 1/10 (10%) | 9 | 0 |
| 7 | 144.7 | 0/10 (0%) | 9 | 1 |
| 8 | 143.1 | 0/10 (0%) | 9 | 1 |
| 9 | 143.7 | 1/10 (10%) | 9 | 0 |
### Acerto do sensor: 25%

| Modelo | Pontuação média | Vitórias | Derrotas | Interrupções |
|---:|---:|---:|---:|---:|
| 1 | 97.1 | 0/10 (0%) | 9 | 1 |
| 2 | 174.5 | 1/10 (10%) | 7 | 2 |
| 3 | 191.5 | 3/10 (30%) | 7 | 0 |
| 4 | 191.5 | 3/10 (30%) | 7 | 0 |
| 5 | 174.5 | 1/10 (10%) | 7 | 2 |
| 6 | 192.2 | 3/10 (30%) | 6 | 1 |
| 7 | 190.3 | 0/10 (0%) | 6 | 4 |
| 8 | 191.2 | 2/10 (20%) | 7 | 1 |
| 9 | 191.2 | 2/10 (20%) | 7 | 1 |
### Acerto do sensor: 50%

| Modelo | Pontuação média | Vitórias | Derrotas | Interrupções |
|---:|---:|---:|---:|---:|
| 1 | 125.9 | 0/10 (0%) | 5 | 5 |
| 2 | 222.8 | 1/10 (10%) | 7 | 2 |
| 3 | 243.8 | 7/10 (70%) | 1 | 2 |
| 4 | 243.8 | 7/10 (70%) | 1 | 2 |
| 5 | 235.7 | 2/10 (20%) | 6 | 2 |
| 6 | 243.2 | 6/10 (60%) | 1 | 3 |
| 7 | 237.8 | 1/10 (10%) | 1 | 8 |
| 8 | 241.2 | 5/10 (50%) | 3 | 2 |
| 9 | 242.4 | 7/10 (70%) | 3 | 0 |
### Acerto do sensor: 75%

| Modelo | Pontuação média | Vitórias | Derrotas | Interrupções |
|---:|---:|---:|---:|---:|
| 1 | 129.6 | 0/10 (0%) | 2 | 8 |
| 2 | 241.3 | 0/10 (0%) | 2 | 8 |
| 3 | 256.8 | 8/10 (80%) | 1 | 1 |
| 4 | 256.8 | 8/10 (80%) | 1 | 1 |
| 5 | 242.5 | 0/10 (0%) | 2 | 8 |
| 6 | 255.6 | 7/10 (70%) | 1 | 2 |
| 7 | 251.5 | 2/10 (20%) | 1 | 7 |
| 8 | 253.1 | 4/10 (40%) | 0 | 6 |
| 9 | 255.8 | 8/10 (80%) | 0 | 2 |
### Acerto do sensor: 90%

| Modelo | Pontuação média | Vitórias | Derrotas | Interrupções |
|---:|---:|---:|---:|---:|
| 1 | 126.6 | 0/10 (0%) | 1 | 9 |
| 2 | 228.8 | 0/10 (0%) | 2 | 8 |
| 3 | 254.2 | 6/10 (60%) | 2 | 2 |
| 4 | 254.2 | 6/10 (60%) | 2 | 2 |
| 5 | 228.8 | 0/10 (0%) | 2 | 8 |
| 6 | 252.7 | 5/10 (50%) | 2 | 3 |
| 7 | 248.3 | 1/10 (10%) | 2 | 7 |
| 8 | 249.9 | 0/10 (0%) | 0 | 10 |
| 9 | 254.0 | 5/10 (50%) | 0 | 5 |

## Análise

Para dizer qual agente se saiu melhor por erro, uso primeiro o maior número de vitórias; em caso de empate, comparo a pontuação média. As interrupções continuam visíveis e não são reclassificadas como derrota.

- **10% de erro:** modelos 3 e 4 empatam com 6 vitórias e 254,2 pontos médios. O modelo 9 tem 5 vitórias, mas 5 interrupções; a média de 254,0 mostra que a pontuação sozinha esconderia a diferença nos resultados.
- **30% de erro:** modelos 3 e 6 têm 5 vitórias; o modelo 6 fica à frente pela média (255,8 contra 254,4).
- **50% de erro:** modelos 3, 4 e 9 têm 7 vitórias. Modelos 3 e 4 empatam na maior média (243,8); o modelo 9 teve zero interrupções, enquanto cada um dos outros dois teve duas.
- **70% de erro:** modelos 8 e 9 empatam: 4 vitórias, 6 derrotas, nenhuma interrupção e 210,4 pontos médios. A pontuação e os resultados também empatam nesta amostra.
- **90% de erro:** modelos 6 e 9 têm uma vitória cada; o modelo 6 lidera pela pontuação média (146,5 contra 143,7). Os modelos 3 e 4 pontuam 131,9 em média, mas não vencem nenhuma partida.

A pontuação e as vitórias medem coisas diferentes. Por exemplo, a 10% de erro, os modelos 8 e 9 pontuam perto de 250 em média, mas têm respetivamente zero e cinco vitórias, com muitas partidas interrompidas. Por isso, a tabela mostra vitórias, derrotas e interrupções junto da pontuação.

### Exemplo de decisão observada

Foi repetida uma partida diagnóstica do modelo 4 no mapa oficial, com semente 10, precisão 0.90 e HMM de 2.ª ordem. No passo 391, Pac-Man estava em `(21, 17)`, virado para baixo, e tinha as quatro saídas legais. A zona **atrás** correspondia à saída para cima. A previsão do HMM atribuía massa 1.0 a essa zona e a crença atual 0.0; como o limiar de perigo é 0.5, a perceção marcou o fantasma atrás. Havia 3 pontos de pastilhas para cima e 0 nas outras saídas, mas o modelo escolheu continuar para baixo, afastando-se da zona detetada. Este é um exemplo concreto da regra de fuga a sobrepor-se à prioridade de pastilhas.

A regra comum às perceções TP1 soma separadamente a massa de `belief` e `prediction` nas células da zona em linha reta, até ao alcance definido ou à primeira parede. A perceção booleana é verdadeira se o maior dos dois totais atingir 0.5. A perceção de distância devolve a primeira célula em que a massa acumulada atinge 0.5, ou `None`. As deteções de perigo ignoram Blinky enquanto está assustado ou inativo.

O registo da decisão está em [exemplo_decisao_modelo_tp1.json](exemplo_decisao_modelo_tp1.json). A partida de diagnóstico foi interrompida deliberadamente depois de capturar a escolha e **não** faz parte das 630 partidas nem das tabelas.
