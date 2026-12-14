# Resultados dos modelos do TP1

## Metodologia

Foram avaliados os modelos Pac-Man 1–9 no mapa oficial `maps/originalClassic-single-ghost.txt`, contra Blinky, com o HMM de 2.ª ordem, 100 sementes (10–109) e limite de 1 000 passos. Cada combinação modelo/precisão tem 100 partidas iniciadas. A pontuação média divide a soma das pontuações por 100, incluindo as partidas interrompidas. A taxa de vitórias também usa as 100 partidas iniciadas como denominador. Derrotas e interrupções são contadas separadamente.

O sensor recebe **precisão**: a probabilidade da leitura estar correta. A taxa de erro é `1 − precisão`. A grelha interna pede erros de 10%, 30%, 50%, 70% e 90%, correspondentes às precisões 0.90, 0.70, 0.50, 0.30 e 0.10. A grelha formal pede precisões 0.10, 0.25, 0.50, 0.75 e 0.90. A união cobre sete precisões; 0.10, 0.50 e 0.90 são partilhadas pelas duas grelhas.

Comando para reproduzir as 100 partidas por condição, a partir de `TP2_AAI`:

```bash
python -B -m testes.demonstrar_fuga --policy tp1 --model 1 2 3 4 5 6 7 8 9 --order 2 --iterations 100 --seed-start 10 --sensor-accuracy 0.1 0.25 0.3 0.5 0.7 0.75 0.9 --max-steps 1000 --version dia13-tp1-hmm2-percepcoes-v1 --output testes/repeticao_modelos_tp1_100_iteracoes.jsonl
```

O avaliador exige um nome de saída novo; o comando acima guarda uma nova execução separada sem substituir os dados usados nesta análise.

Foram validados **6 300 registos** e 6 300 combinações únicas de modelo, precisão e semente. Cada condição tem 100 sementes. Houve 1 431 vitórias, 3 241 derrotas e 1 628 interrupções por limite de passos. Dados brutos por partida: [avaliacao_modelos_tp1_ordem2_100_iteracoes.jsonl](../testes/avaliacao_modelos_tp1_ordem2_100_iteracoes.jsonl). O lote anterior de dez partidas por condição foi preservado em [avaliacao_modelos_tp1_ordem2_10_iteracoes.jsonl](../testes/avaliacao_modelos_tp1_ordem2_10_iteracoes.jsonl), mas não é usado nas tabelas atualizadas. Os lotes `visits` são uma referência separada e também não entram nestes resultados.

## Grelha interna por taxa de erro

Cada linha mostra a média de pontuação, vitórias/100 (percentagem), derrotas e interrupções.

### Erro do sensor: 10%

| Modelo | Pontuação média | Vitórias | Derrotas | Interrupções |
|---:|---:|---:|---:|---:|
| 1 | 126.14 | 0/100 (0%) | 26 | 74 |
| 2 | 233.24 | 3/100 (3%) | 20 | 77 |
| 3 | 252.38 | 53/100 (53%) | 29 | 18 |
| 4 | 252.38 | 53/100 (53%) | 29 | 18 |
| 5 | 233.24 | 3/100 (3%) | 20 | 77 |
| 6 | 251.71 | 45/100 (45%) | 29 | 26 |
| 7 | 248.31 | 10/100 (10%) | 30 | 60 |
| 8 | 250.08 | 16/100 (16%) | 24 | 60 |
| 9 | 252.90 | 49/100 (49%) | 26 | 25 |

### Erro do sensor: 30%

| Modelo | Pontuação média | Vitórias | Derrotas | Interrupções |
|---:|---:|---:|---:|---:|
| 1 | 128.99 | 0/100 (0%) | 31 | 69 |
| 2 | 231.35 | 4/100 (4%) | 36 | 60 |
| 3 | 250.75 | 54/100 (54%) | 32 | 14 |
| 4 | 250.62 | 53/100 (53%) | 33 | 14 |
| 5 | 234.07 | 4/100 (4%) | 36 | 60 |
| 6 | 250.55 | 47/100 (47%) | 33 | 20 |
| 7 | 247.61 | 12/100 (12%) | 33 | 55 |
| 8 | 250.54 | 34/100 (34%) | 29 | 37 |
| 9 | 251.78 | 55/100 (55%) | 29 | 16 |

### Erro do sensor: 50%

| Modelo | Pontuação média | Vitórias | Derrotas | Interrupções |
|---:|---:|---:|---:|---:|
| 1 | 120.92 | 0/100 (0%) | 44 | 56 |
| 2 | 216.55 | 17/100 (17%) | 52 | 31 |
| 3 | 235.56 | 57/100 (57%) | 33 | 10 |
| 4 | 235.56 | 57/100 (57%) | 33 | 10 |
| 5 | 221.77 | 19/100 (19%) | 50 | 31 |
| 6 | 235.00 | 52/100 (52%) | 34 | 14 |
| 7 | 232.07 | 15/100 (15%) | 34 | 51 |
| 8 | 234.29 | 41/100 (41%) | 35 | 24 |
| 9 | 234.93 | 53/100 (53%) | 38 | 9 |

### Erro do sensor: 70%

| Modelo | Pontuação média | Vitórias | Derrotas | Interrupções |
|---:|---:|---:|---:|---:|
| 1 | 107.04 | 0/100 (0%) | 61 | 39 |
| 2 | 173.18 | 13/100 (13%) | 76 | 11 |
| 3 | 205.63 | 24/100 (24%) | 74 | 2 |
| 4 | 205.63 | 24/100 (24%) | 74 | 2 |
| 5 | 189.98 | 18/100 (18%) | 69 | 13 |
| 6 | 206.91 | 26/100 (26%) | 68 | 6 |
| 7 | 205.80 | 7/100 (7%) | 68 | 25 |
| 8 | 208.19 | 26/100 (26%) | 56 | 18 |
| 9 | 208.36 | 34/100 (34%) | 61 | 5 |

### Erro do sensor: 90%

| Modelo | Pontuação média | Vitórias | Derrotas | Interrupções |
|---:|---:|---:|---:|---:|
| 1 | 66.04 | 0/100 (0%) | 97 | 3 |
| 2 | 118.70 | 2/100 (2%) | 97 | 1 |
| 3 | 124.93 | 3/100 (3%) | 97 | 0 |
| 4 | 124.93 | 3/100 (3%) | 97 | 0 |
| 5 | 119.87 | 2/100 (2%) | 97 | 1 |
| 6 | 130.74 | 6/100 (6%) | 94 | 0 |
| 7 | 128.21 | 2/100 (2%) | 95 | 3 |
| 8 | 129.27 | 5/100 (5%) | 93 | 2 |
| 9 | 129.32 | 4/100 (4%) | 95 | 1 |

## Grelha formal por taxa de acerto

Esta tabela usa a precisão do sensor diretamente. Os níveis 10%, 50% e 90% filtram as mesmas partidas já apresentadas na grelha interna.

### Acerto do sensor: 10%

| Modelo | Pontuação média | Vitórias | Derrotas | Interrupções |
|---:|---:|---:|---:|---:|
| 1 | 66.04 | 0/100 (0%) | 97 | 3 |
| 2 | 118.70 | 2/100 (2%) | 97 | 1 |
| 3 | 124.93 | 3/100 (3%) | 97 | 0 |
| 4 | 124.93 | 3/100 (3%) | 97 | 0 |
| 5 | 119.87 | 2/100 (2%) | 97 | 1 |
| 6 | 130.74 | 6/100 (6%) | 94 | 0 |
| 7 | 128.21 | 2/100 (2%) | 95 | 3 |
| 8 | 129.27 | 5/100 (5%) | 93 | 2 |
| 9 | 129.32 | 4/100 (4%) | 95 | 1 |

### Acerto do sensor: 25%

| Modelo | Pontuação média | Vitórias | Derrotas | Interrupções |
|---:|---:|---:|---:|---:|
| 1 | 99.07 | 0/100 (0%) | 78 | 22 |
| 2 | 169.35 | 12/100 (12%) | 83 | 5 |
| 3 | 192.73 | 25/100 (25%) | 74 | 1 |
| 4 | 192.73 | 25/100 (25%) | 74 | 1 |
| 5 | 179.37 | 14/100 (14%) | 81 | 5 |
| 6 | 196.58 | 32/100 (32%) | 65 | 3 |
| 7 | 194.83 | 7/100 (7%) | 65 | 28 |
| 8 | 196.36 | 20/100 (20%) | 66 | 14 |
| 9 | 196.35 | 25/100 (25%) | 68 | 7 |

### Acerto do sensor: 50%

| Modelo | Pontuação média | Vitórias | Derrotas | Interrupções |
|---:|---:|---:|---:|---:|
| 1 | 120.92 | 0/100 (0%) | 44 | 56 |
| 2 | 216.55 | 17/100 (17%) | 52 | 31 |
| 3 | 235.56 | 57/100 (57%) | 33 | 10 |
| 4 | 235.56 | 57/100 (57%) | 33 | 10 |
| 5 | 221.77 | 19/100 (19%) | 50 | 31 |
| 6 | 235.00 | 52/100 (52%) | 34 | 14 |
| 7 | 232.07 | 15/100 (15%) | 34 | 51 |
| 8 | 234.29 | 41/100 (41%) | 35 | 24 |
| 9 | 234.93 | 53/100 (53%) | 38 | 9 |

### Acerto do sensor: 75%

| Modelo | Pontuação média | Vitórias | Derrotas | Interrupções |
|---:|---:|---:|---:|---:|
| 1 | 125.84 | 0/100 (0%) | 29 | 71 |
| 2 | 231.70 | 3/100 (3%) | 33 | 64 |
| 3 | 250.39 | 58/100 (58%) | 24 | 18 |
| 4 | 250.39 | 58/100 (58%) | 24 | 18 |
| 5 | 233.75 | 3/100 (3%) | 33 | 64 |
| 6 | 249.77 | 54/100 (54%) | 23 | 23 |
| 7 | 246.07 | 11/100 (11%) | 24 | 65 |
| 8 | 247.51 | 25/100 (25%) | 25 | 50 |
| 9 | 249.81 | 54/100 (54%) | 25 | 21 |

### Acerto do sensor: 90%

| Modelo | Pontuação média | Vitórias | Derrotas | Interrupções |
|---:|---:|---:|---:|---:|
| 1 | 126.14 | 0/100 (0%) | 26 | 74 |
| 2 | 233.24 | 3/100 (3%) | 20 | 77 |
| 3 | 252.38 | 53/100 (53%) | 29 | 18 |
| 4 | 252.38 | 53/100 (53%) | 29 | 18 |
| 5 | 233.24 | 3/100 (3%) | 20 | 77 |
| 6 | 251.71 | 45/100 (45%) | 29 | 26 |
| 7 | 248.31 | 10/100 (10%) | 30 | 60 |
| 8 | 250.08 | 16/100 (16%) | 24 | 60 |
| 9 | 252.90 | 49/100 (49%) | 26 | 25 |

## Análise

Para identificar o melhor modelo em cada taxa de erro, comparo primeiro o número de vitórias; em caso de empate, comparo a pontuação média. As interrupções continuam separadas das derrotas.

- **10% de erro:** modelos 3 e 4 empatam com 53 vitórias e média de 252.38 pontos. O modelo 9 tem média ligeiramente superior (252.90), mas menos vitórias (49), por isso a comparação de métricas em conjunto favorece 3 e 4.
- **30% de erro:** modelo 9 lidera com 55 vitórias, média 251.78, 29 derrotas e 16 interrupções. O modelo 3 fica próximo, com 54 vitórias.
- **50% de erro:** modelos 3 e 4 empatam com 57 vitórias e média de 235.56. O modelo 9 tem 53 vitórias, média 234.93 e menos interrupções (9 contra 10).
- **70% de erro:** modelo 9 lidera com 34 vitórias, média 208.36, 61 derrotas e 5 interrupções. O modelo 8 tem pontuação próxima (208.19), mas 26 vitórias e 18 interrupções. Aqui a pontuação isolada quase esconde a diferença de vitórias.
- **90% de erro:** modelo 6 lidera com 6 vitórias e média 130.74. O modelo 8 chega a média 129.27 e 5 vitórias; modelo 9 tem média 129.32 e 4 vitórias. Com 90% de erro, a maioria das partidas termina em derrota, mesmo para os melhores agentes.

### Pontuação e resultado final

A pontuação mede pastilhas recolhidas; a vitória exige limpar o mapa. A 10% de erro, o modelo 9 tem a maior média, mas menos vitórias que os modelos 3 e 4. A 70% de erro, 8 e 9 têm médias semelhantes, mas 9 vence mais partidas e interrompe menos. Estes casos justificam apresentar pontuação, vitórias, derrotas e interrupções lado a lado.

Os resultados formais confirmam a mesma leitura em alguns níveis: com 25% de acerto (75% de erro), o modelo 6 lidera com 32 vitórias e média 196.58; com 75% de acerto (25% de erro), os modelos 3 e 4 empatam em 58 vitórias e média 250.39. São 100 partidas por condição, mas ainda se trata de amostras finitas e específicas deste mapa.

### Decisão observada em jogo

Foi repetida uma partida diagnóstica do modelo 4 no mapa oficial, com semente 10, precisão 0.90 e HMM de 2.ª ordem. No passo 391, Pac-Man estava em `(21, 17)`, virado para baixo, e tinha as quatro saídas legais. “Atrás” correspondia à saída para cima. A previsão do HMM atribuía massa 1.0 a essa zona e a crença atual 0.0. Como o maior total excede o limiar 0.5, a perceção marcou o fantasma atrás. Havia 3 pontos de pastilhas para cima e 0 nas restantes saídas; o modelo escolheu continuar para baixo. A regra de perigo prevaleceu sobre a escolha da saída com mais pontos.

O registo está em [exemplo_decisao_modelo_tp1.json](../testes/exemplo_decisao_modelo_tp1.json). A partida de diagnóstico foi interrompida deliberadamente após capturar a escolha e não faz parte das 6 300 partidas.

### Conversão da crença e previsão em perceções

Para cada direção, o adaptador soma separadamente a massa de `belief` e `prediction` nas células da zona em linha reta, até ao alcance definido ou à primeira parede. A perceção booleana é verdadeira se o maior dos dois totais atingir 0.5. A perceção de distância devolve a primeira célula em que a massa acumulada atinge 0.5, ou `None`. Deteções de perigo ignoram Blinky quando está assustado ou inativo, consultando o estado e não as coordenadas verdadeiras. A mesma regra e limiar foram usados para todos os modelos.
