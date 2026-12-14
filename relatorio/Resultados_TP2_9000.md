# TP2 — Resultados das 9 000 partidas

## Protocolo

Versão experimental `1b62ad02314aef7d`. [Dados por partida](../testes/campanha_tp2_9000.jsonl) · [Avaliação](../testes/campanha.py) · [Validação e tabelas](../testes/resumir_campanha.py).

Cada modelo jogou com as sementes 1 a 100 em cada uma das cinco precisões e nas duas ordens. O mapa foi `originalClassic-single-ghost.txt`, com Blinky e movimento aleatório quando assustado. A experiência usa o ciclo do motor do projeto, com a apresentação gráfica desativada. O avaliador observa a posição real só depois de a ação ter sido escolhida, antes do movimento.

Uma partida que ainda decorria ao fim de 3 000 passos ficou registada como interrupção. A média inclui os pontos acumulados até ao fim ou ao limite. A taxa de vitória divide as vitórias por todas as partidas da condição. Uma pontuação elevada pode coexistir com a falta de progresso.

## Comparação por modelo

Cada linha reúne 500 jogos com igual peso para cada precisão. A última coluna conta os jogos com pelo menos 500 passos consecutivos sem recolher uma pastilha. Este indicador mede estagnação e por si só não demonstra um ciclo.

| Modelo | Ordem | Média | Vitórias | Derrotas | Interrupções | Taxa de vitória | Estagnação |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 117.79 | 0 | 244 | 256 | 0.0% | 272 |
| 1 | 2 | 133.42 | 0 | 197 | 303 | 0.0% | 340 |
| 2 | 1 | 190.20 | 115 | 251 | 134 | 23.0% | 182 |
| 2 | 2 | 203.79 | 60 | 206 | 234 | 12.0% | 264 |
| 3 | 1 | 194.02 | 211 | 244 | 45 | 42.2% | 71 |
| 3 | 2 | 212.57 | 242 | 176 | 82 | 48.4% | 101 |
| 4 | 1 | 193.97 | 210 | 244 | 46 | 42.0% | 75 |
| 4 | 2 | 212.78 | 243 | 174 | 83 | 48.6% | 103 |
| 5 | 1 | 191.17 | 114 | 249 | 137 | 22.8% | 188 |
| 5 | 2 | 203.54 | 40 | 206 | 254 | 8.0% | 280 |
| 6 | 1 | 224.82 | 210 | 183 | 107 | 42.0% | 145 |
| 6 | 2 | 229.51 | 165 | 131 | 204 | 33.0% | 231 |
| 7 | 1 | 223.01 | 120 | 195 | 185 | 24.0% | 213 |
| 7 | 2 | 227.74 | 115 | 165 | 220 | 23.0% | 255 |
| 8 | 1 | 227.15 | 236 | 188 | 76 | 47.2% | 118 |
| 8 | 2 | 234.59 | 246 | 130 | 124 | 49.2% | 191 |
| 9 | 1 | 226.07 | 226 | 195 | 79 | 45.2% | 117 |
| 9 | 2 | 233.09 | 203 | 131 | 166 | 40.6% | 201 |

## Qualidade da estimativa e da previsão

As percentagens abaixo dão o mesmo peso a cada decisão. Os jogos mais longos contribuem mais. A estimativa compara a célula mais provável após a leitura com a posição real no mesmo instante. A previsão compara o máximo previsto no instante anterior com a posição atual, excluindo os reaparecimentos e a primeira leitura. Os empates usam a primeira célula na ordem do mapa. A massa média indica a probabilidade que o filtro atribuiu à posição real. Uma massa nula significa que o filtro excluiu por completo a posição verdadeira.

| Precisão | Ordem | Decisões | Acerto atual | Acerto futuro | Massa média real | Massa nula | Reaparecimentos observados |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 10% | 1 | 252103 | 8.70% | 4.04% | 5.80% | 0 | 317 |
| 10% | 2 | 330607 | 40.40% | 36.17% | 31.28% | 0 | 205 |
| 25% | 1 | 395475 | 23.37% | 3.34% | 26.05% | 0 | 211 |
| 25% | 2 | 758033 | 75.07% | 67.54% | 72.43% | 0 | 95 |
| 50% | 1 | 1091741 | 49.92% | 1.20% | 62.25% | 0 | 80 |
| 50% | 2 | 1607947 | 90.91% | 82.19% | 90.34% | 0 | 29 |
| 75% | 1 | 1658577 | 74.94% | 0.78% | 84.37% | 0 | 28 |
| 75% | 2 | 1993601 | 97.12% | 88.70% | 96.71% | 0 | 9 |
| 90% | 1 | 1737623 | 89.99% | 0.75% | 94.28% | 0 | 5 |
| 90% | 2 | 2045201 | 99.09% | 91.10% | 98.91% | 0 | 0 |

Na primeira ordem, uma leitura precisa concentra a massa na célula atual. No corredor, esta massa divide-se em partes iguais pelas duas saídas. Uma pequena massa residual em células anteriores pode tornar a célula de proveniência o máximo da previsão, precisamente o regresso que o fantasma evita. Assim, um acerto futuro baixo no máximo não implica probabilidade nula no destino correto. A ordem 2 retém a direção inferida pelos pares e elimina o regresso onde há alternativas. No [ensaio sobre trajetórias idênticas](Previsoes_Pareadas.md) do modelo 9 com semente 11 e precisão de 90%, o máximo da previsão de primeira ordem apontou para a célula anterior em 98,77% dos 649 passos elegíveis. O fantasma regressou em apenas 0,77%. A ordem 2 acertou no destino em 86,44% dos passos, contra 1,54% na ordem 1. Apesar disso, a ordem 1 ainda atribuiu, em média, 44,23% de massa ao destino real.

## Efeito da segunda ordem na conclusão do mapa

Cada par usa o mesmo modelo, precisão e semente. A semente igual não garante leituras iguais ao longo do jogo, pois as ações alteram a trajetória e os momentos de consumo. As diferenças são descritivas. Uma previsão mais precisa pode coexistir com uma rota repetitiva.

| Modelo | Vitória só na 1.ª | Vitória só na 2.ª | Vitória em ambas | Sem vitória em ambas | Variação da taxa (p.p.) |
|---:|---:|---:|---:|---:|---:|
| 1 | 0 | 0 | 0 | 500 | +0.0 |
| 2 | 99 | 44 | 16 | 341 | -11.0 |
| 3 | 56 | 87 | 155 | 202 | +6.2 |
| 4 | 54 | 87 | 156 | 203 | +6.6 |
| 5 | 105 | 31 | 9 | 355 | -14.8 |
| 6 | 116 | 71 | 94 | 219 | -9.0 |
| 7 | 66 | 61 | 54 | 319 | -1.0 |
| 8 | 84 | 94 | 152 | 170 | +2.0 |
| 9 | 108 | 85 | 118 | 189 | -4.6 |

## Limitações observadas

O modelo 1 reage ao perigo sem procurar comida explicitamente. Os modelos 2 a 7 podem repetir a mesma saída quando nenhuma pastilha é visível. Com o modelo 2, ordem 2, precisão de 75% e semente 1, o avaliador encontrou duas voltas iguais de 30 passos a partir do passo 487, com 243 pontos. Na interseção do passo 489, as três saídas tinham zero pontos de comida visível. A partida terminou no limite com seis pastilhas por recolher. Reproduzir com `python -B -m testes.diagnosticar_ciclo --model 2 --seed 1 --sensor-accuracy 0.75`.

Os modelos 8 e 9 tentam contrariar estes ciclos com um desvio pendente. Se não surgir uma esquerda disponível e segura, a memória não garante o fim do ciclo. A direção do máximo também pode apontar para um fantasma separado por uma parede ou para uma hipótese com pouca massa. A audição global não fornece uma rota até à posição estimada.

## Resultados por precisão — ordem 1

| Modelo | Precisão | Falha | Média | Vitórias | Derrotas | Interrupções | Taxa de vitória |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 10% | 90% | 66.69 | 0 | 99 | 1 | 0.0% |
| 1 | 25% | 75% | 99.04 | 0 | 96 | 4 | 0.0% |
| 1 | 50% | 50% | 132.31 | 0 | 45 | 55 | 0.0% |
| 1 | 75% | 25% | 144.10 | 0 | 4 | 96 | 0.0% |
| 1 | 90% | 10% | 146.83 | 0 | 0 | 100 | 0.0% |
| 2 | 10% | 90% | 122.36 | 2 | 98 | 0 | 2.0% |
| 2 | 25% | 75% | 142.89 | 3 | 95 | 2 | 3.0% |
| 2 | 50% | 50% | 216.49 | 38 | 43 | 19 | 38.0% |
| 2 | 75% | 25% | 232.68 | 29 | 13 | 58 | 29.0% |
| 2 | 90% | 10% | 236.60 | 43 | 2 | 55 | 43.0% |
| 3 | 10% | 90% | 118.59 | 2 | 98 | 0 | 2.0% |
| 3 | 25% | 75% | 146.59 | 9 | 91 | 0 | 9.0% |
| 3 | 50% | 50% | 220.43 | 54 | 38 | 8 | 54.0% |
| 3 | 75% | 25% | 241.21 | 72 | 12 | 16 | 72.0% |
| 3 | 90% | 10% | 243.29 | 74 | 5 | 21 | 74.0% |
| 4 | 10% | 90% | 118.37 | 2 | 98 | 0 | 2.0% |
| 4 | 25% | 75% | 146.67 | 8 | 92 | 0 | 8.0% |
| 4 | 50% | 50% | 220.21 | 53 | 39 | 8 | 53.0% |
| 4 | 75% | 25% | 241.64 | 74 | 10 | 16 | 74.0% |
| 4 | 90% | 10% | 242.98 | 73 | 5 | 22 | 73.0% |
| 5 | 10% | 90% | 123.88 | 3 | 97 | 0 | 3.0% |
| 5 | 25% | 75% | 143.95 | 4 | 94 | 2 | 4.0% |
| 5 | 50% | 50% | 218.67 | 38 | 41 | 21 | 38.0% |
| 5 | 75% | 25% | 232.54 | 29 | 14 | 57 | 29.0% |
| 5 | 90% | 10% | 236.81 | 40 | 3 | 57 | 40.0% |
| 6 | 10% | 90% | 188.62 | 2 | 97 | 1 | 2.0% |
| 6 | 25% | 75% | 219.54 | 24 | 66 | 10 | 24.0% |
| 6 | 50% | 50% | 237.35 | 67 | 16 | 17 | 67.0% |
| 6 | 75% | 25% | 239.78 | 60 | 3 | 37 | 60.0% |
| 6 | 90% | 10% | 238.81 | 57 | 1 | 42 | 57.0% |
| 7 | 10% | 90% | 191.33 | 2 | 96 | 2 | 2.0% |
| 7 | 25% | 75% | 216.61 | 21 | 74 | 5 | 21.0% |
| 7 | 50% | 50% | 237.29 | 42 | 24 | 34 | 42.0% |
| 7 | 75% | 25% | 234.66 | 25 | 1 | 74 | 25.0% |
| 7 | 90% | 10% | 235.18 | 30 | 0 | 70 | 30.0% |
| 8 | 10% | 90% | 194.78 | 4 | 96 | 0 | 4.0% |
| 8 | 25% | 75% | 218.52 | 28 | 71 | 1 | 28.0% |
| 8 | 50% | 50% | 240.75 | 77 | 16 | 7 | 77.0% |
| 8 | 75% | 25% | 242.90 | 74 | 5 | 21 | 74.0% |
| 8 | 90% | 10% | 238.80 | 53 | 0 | 47 | 53.0% |
| 9 | 10% | 90% | 189.52 | 3 | 97 | 0 | 3.0% |
| 9 | 25% | 75% | 219.39 | 23 | 77 | 0 | 23.0% |
| 9 | 50% | 50% | 240.69 | 79 | 13 | 8 | 79.0% |
| 9 | 75% | 25% | 241.87 | 66 | 3 | 31 | 66.0% |
| 9 | 90% | 10% | 238.86 | 55 | 5 | 40 | 55.0% |

## Resultados por precisão — ordem 2

| Modelo | Precisão | Falha | Média | Vitórias | Derrotas | Interrupções | Taxa de vitória |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 10% | 90% | 96.83 | 0 | 100 | 0 | 0.0% |
| 1 | 25% | 75% | 132.43 | 0 | 81 | 19 | 0.0% |
| 1 | 50% | 50% | 148.88 | 0 | 15 | 85 | 0.0% |
| 1 | 75% | 25% | 145.55 | 0 | 0 | 100 | 0.0% |
| 1 | 90% | 10% | 143.41 | 0 | 1 | 99 | 0.0% |
| 2 | 10% | 90% | 139.46 | 3 | 97 | 0 | 3.0% |
| 2 | 25% | 75% | 189.79 | 19 | 74 | 7 | 19.0% |
| 2 | 50% | 50% | 220.35 | 19 | 31 | 50 | 19.0% |
| 2 | 75% | 25% | 234.39 | 10 | 3 | 87 | 10.0% |
| 2 | 90% | 10% | 234.94 | 9 | 1 | 90 | 9.0% |
| 3 | 10% | 90% | 147.91 | 8 | 92 | 0 | 8.0% |
| 3 | 25% | 75% | 199.76 | 37 | 59 | 4 | 37.0% |
| 3 | 50% | 50% | 229.38 | 67 | 18 | 15 | 67.0% |
| 3 | 75% | 25% | 241.76 | 60 | 5 | 35 | 60.0% |
| 3 | 90% | 10% | 244.05 | 70 | 2 | 28 | 70.0% |
| 4 | 10% | 90% | 148.56 | 8 | 92 | 0 | 8.0% |
| 4 | 25% | 75% | 199.78 | 37 | 59 | 4 | 37.0% |
| 4 | 50% | 50% | 229.21 | 66 | 18 | 16 | 66.0% |
| 4 | 75% | 25% | 242.60 | 63 | 3 | 34 | 63.0% |
| 4 | 90% | 10% | 243.74 | 69 | 2 | 29 | 69.0% |
| 5 | 10% | 90% | 140.59 | 3 | 97 | 0 | 3.0% |
| 5 | 25% | 75% | 192.09 | 17 | 76 | 7 | 17.0% |
| 5 | 50% | 50% | 223.47 | 9 | 30 | 61 | 9.0% |
| 5 | 75% | 25% | 231.07 | 8 | 3 | 89 | 8.0% |
| 5 | 90% | 10% | 230.48 | 3 | 0 | 97 | 3.0% |
| 6 | 10% | 90% | 209.98 | 19 | 81 | 0 | 19.0% |
| 6 | 25% | 75% | 231.92 | 47 | 38 | 15 | 47.0% |
| 6 | 50% | 50% | 233.77 | 40 | 10 | 50 | 40.0% |
| 6 | 75% | 25% | 234.98 | 30 | 2 | 68 | 30.0% |
| 6 | 90% | 10% | 236.92 | 29 | 0 | 71 | 29.0% |
| 7 | 10% | 90% | 209.38 | 10 | 90 | 0 | 10.0% |
| 7 | 25% | 75% | 231.50 | 35 | 50 | 15 | 35.0% |
| 7 | 50% | 50% | 231.44 | 23 | 23 | 54 | 23.0% |
| 7 | 75% | 25% | 232.55 | 24 | 2 | 74 | 24.0% |
| 7 | 90% | 10% | 233.84 | 23 | 0 | 77 | 23.0% |
| 8 | 10% | 90% | 212.31 | 18 | 82 | 0 | 18.0% |
| 8 | 25% | 75% | 237.49 | 62 | 36 | 2 | 62.0% |
| 8 | 50% | 50% | 241.81 | 73 | 10 | 17 | 73.0% |
| 8 | 75% | 25% | 243.05 | 60 | 2 | 38 | 60.0% |
| 8 | 90% | 10% | 238.28 | 33 | 0 | 67 | 33.0% |
| 9 | 10% | 90% | 212.18 | 21 | 79 | 0 | 21.0% |
| 9 | 25% | 75% | 235.85 | 52 | 40 | 8 | 52.0% |
| 9 | 50% | 50% | 237.71 | 46 | 10 | 44 | 46.0% |
| 9 | 75% | 25% | 240.87 | 43 | 2 | 55 | 43.0% |
| 9 | 90% | 10% | 238.84 | 41 | 0 | 59 | 41.0% |
