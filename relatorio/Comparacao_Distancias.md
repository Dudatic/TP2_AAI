# Que distância usar na perceção auditiva?

**Recomendação para o modelo 8 de segunda ordem — manter Manhattan.** Com os limiares atuais, Manhattan obteve 246 vitórias em 500 jogos (49,2%) e a euclidiana 244 (48,8%). Ambas tiveram 124 interrupções. A vantagem de duas vitórias é pequena e não demonstra superioridade estatística. A troca também não resolveu os ciclos observados com sensores precisos.

[Consultar as 90 condições e os resultados emparelhados](Tabelas_Distancias.md) · [Consultar o diagnóstico original do modelo 8](Analise_Desfechos.md)

## Síntese para o relatório

Comparámos a distância de Manhattan com a euclidiana na conversão da posição mais provável do fantasma em alertas de perigo. Mantivemos os limiares dos nove modelos e executámos cada combinação de modelo, ordem do HMM e precisão do sensor com as mesmas 100 sementes. Nos 9 000 pares de jogos, Manhattan obteve 2 756 vitórias (30,6%) e a euclidiana 2 546 (28,3%). A euclidiana aumentou ligeiramente a pontuação média, mas registou mais 146 mortes e 64 interrupções. O efeito dependeu da ordem do HMM. Na primeira ordem, a euclidiana perdeu 235 vitórias. Na segunda ordem, ganhou 25. Estes resultados referem-se à substituição direta da distância sem recalibrar os limiares.

| Métrica | Pontos médios | Vitórias | Mortes | Interrupções | Jogos com ≥500 passos seguidos sem comer |
|---|---:|---:|---:|---:|---:|
| Manhattan | 204,40 | 2 756 | 3 509 | 2 735 | 3 347 |
| Euclidiana | 204,65 | 2 546 | 3 655 | 2 799 | 3 394 |

A diferença média calculada antes de arredondar foi de +0,24 pontos para a euclidiana. Uma captura acrescenta dez pontos e pode compensar várias pastilhas em falta na pontuação. Para avaliar a conclusão do mapa, usámos a vitória como critério principal.

### O que revelam os pares de sementes

Dos 9 000 pares, 2 147 terminaram em vitória nas duas variantes, 609 apenas com Manhattan e 399 apenas com a euclidiana. Em 1 277 pares mudou o desfecho entre vitória, morte e interrupção. Somando as 90 condições de cada semente, Manhattan venceu mais jogos em 65 sementes, a euclidiana em 25 e houve empate em 10.

| Ordem | Vitórias M | Vitórias E | Só M | Só E | Variação E − M | Mortes E − M | Interrupções E − M |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1.ª | 1 442 | 1 207 | 375 | 140 | −235 | +148 | +87 |
| 2.ª | 1 314 | 1 339 | 234 | 259 | +25 | −2 | −23 |

Na segunda ordem, a euclidiana melhorou a taxa agregada de vitória em quatro das cinco precisões. A exceção foi 90%, com menos 35 vitórias, uma morte a menos e 36 interrupções adicionais. Nesse cenário, a diferença está sobretudo na capacidade de terminar o mapa.

### Onde está a maior diferença?

Os modelos 1 a 5 explicam 207 das 210 vitórias líquidas perdidas. Nas trajetórias euclidianas destes modelos, as duas fórmulas colocariam a mesma estimativa em lados opostos do limiar de quatro casas em 103 155 de 6 508 717 decisões (1,58%). Nos modelos 6 a 9, com limiar de urgência de três casas, foram 795 de 5 518 101 decisões (0,014%). Estas frequências dependem também das trajetórias e regras de cada modelo.

No modelo 5, a euclidiana passou de 114 para 28 vitórias na primeira ordem e de 40 para 65 na segunda. No modelo 3 de segunda ordem, a diferença líquida de cinco vitórias esconde 80 sementes vencidas só com Manhattan e 75 só com a euclidiana.

Em 4 509 trajetórias euclidianas nunca ocorreu um contraste de limiar. Em todas elas, a pontuação, a duração e o desfecho coincidiram com Manhattan. Nos outros 4 491 pares, pelo menos um destes três resultados mudou em 3 186. Um contraste é uma diferença de classificação da posição estimada antes de aplicar o alerta de previsão. A contagem não equivale ao número de ações diferentes.

### Modelo 8 de segunda ordem

| Precisão | Vitórias M / E | Mortes M / E | Interrupções M / E | Pontos M / E |
|---|---:|---:|---:|---:|
| 10% | 18 / 17 | 82 / 83 | 0 / 0 | 212,31 / 212,24 |
| 25% | 62 / 61 | 36 / 37 | 2 / 2 | 237,49 / 237,36 |
| 50% | 73 / 73 | 10 / 10 | 17 / 17 | 241,81 / 241,81 |
| 75% | 60 / 60 | 2 / 2 | 38 / 38 | 243,05 / 243,05 |
| 90% | 33 / 33 | 0 / 0 | 67 / 67 | 238,28 / 238,28 |

A classificação inicial de urgência mudou apenas 60 vezes nas 682 916 decisões observadas com a euclidiana, em 28 dos 500 jogos. A 90% de precisão, as duas variantes terminaram 67 jogos por limite de passos e nenhuma por morte. Para estudar esse problema, faz mais sentido avaliar a regra de exploração em interseções do que voltar a trocar apenas a distância.

## O que muda na decisão

A função [update_hearing](../pacman_perceptions.py) obtém o deslocamento entre o Pac-Man e a célula mais provável do fantasma. As duas variantes recebem a mesma informação. Manhattan usa `|dx| + |dy|` e a euclidiana usa `√(dx² + dy²)`, sem arredondamento. Nenhuma calcula a distância de um caminho entre paredes. O alerta por previsão de colisão numa casa adjacente mantém prioridade nas duas versões.

| Modelos | Regra que usa a distância | Deslocamentos absolutos que mudam a classificação | Manhattan | Euclidiana |
|---|---|---|---:|---:|
| 1–5 | Detetar perigo até 4 casas | (2, 3) e (3, 2) | 5 | 3,61 |
| 6–9 | Considerar perigo urgente até 3 casas | (2, 2) | 4 | 2,83 |

Em linha reta, as distâncias são iguais. Mesmo fora dos eixos, uma diferença numérica só muda o lado do limiar nestes casos, confirmados por [enumeração dos deslocamentos](../testes/teste_distancias.py). A euclidiana pode antecipar um alerta. Esse alerta pode evitar uma colisão ou levar o agente a abandonar uma saída útil. Além disso, uma diferença de classificação pode não alterar a ação, por exemplo, quando só existe uma saída.

### Quatro decisões reproduzidas

Os exemplos foram escolhidos por ilustrarem efeitos opostos. Todos usam a primeira ordem. O passo começa em zero e identifica a primeira ação diferente das duas partidas. A coluna «Massa» é a probabilidade da célula estimada nesse instante, igual para ambas as variantes. As direções são absolutas, tal como no registo do motor.

| Modelo | Precisão | Semente | Passo | Massa | Decisão M e resultado | Decisão E e resultado |
|---|---:|---:|---:|---:|---|---|
| 3 | 25% | 9 | 108 | 83,99% | Esquerda, morte com 103 pontos | Cima, vitória com 249 pontos |
| 3 | 25% | 30 | 286 | 27,87% | Cima, vitória com 249 pontos | Baixo, morte com 256 pontos |
| 8 | 25% | 54 | 224 | 49,26% | Baixo, morte com 192 pontos | Cima, vitória com 259 pontos |
| 8 | 50% | 87 | 560 | 33,39% | Direita, vitória com 259 pontos | Esquerda, morte com 238 pontos |

**Modelo 3.** Na semente 9, o Pac-Man estava em (24, 23) e a estimativa em (21, 21). Tanto à esquerda como em cima havia três pontos visíveis. A euclidiana assinalou a esquerda como perigosa e o agente subiu. Na semente 30, em (6, 11), o alerta apontava para cima, com a estimativa em (4, 8). Subir dava acesso a três pontos visíveis, descer a zero. A euclidiana provocou a inversão. O agente acabou por somar mais pontos mas morreu antes de limpar o mapa.

**Modelo 8.** Na semente 54, o deslocamento estimado era (−2, 2). O alerta de urgência fê-lo inverter o sentido e evitou a morte imediata. Na semente 87, o deslocamento era (2, −2). A inversão foi seguida de uma morte no movimento seguinte. Em ambos os casos, não havia comida visível em nenhuma das duas saídas. A distância altera a reação a uma hipótese que pode estar errada. Estes exemplos identificam a primeira divergência, sem atribuir todos os acontecimentos posteriores a uma única decisão.

## Como interpretar a experiência na defesa

**O HMM melhorou com a euclidiana?** A métrica só é aplicada depois da atualização bayesiana. Para as mesmas leituras e acontecimentos, a crença e a previsão são iguais. Depois de uma decisão diferente, as posições e as leituras futuras podem divergir. Usar sementes iguais permite emparelhar condições, mas não garante observações idênticas até ao fim.

**Porque mantivemos os limiares?** Para comparar a substituição direta da fórmula sem ajustar simultaneamente as regras de decisão. A região de alerta ficou maior nas diagonais. O teste não permite concluir qual seria a melhor métrica se cada uma tivesse limiares otimizados.

**O que conta como vitória?** Recolher todas as pastilhas. Uma morte corresponde a uma colisão fatal e uma interrupção a atingir 3 000 passos com o jogo ainda ativo. A taxa de vitória inclui todos os jogos no denominador. A média de pontos inclui a pontuação das partidas interrompidas. Um intervalo sem comer é um indicador de estagnação e não demonstra, por si só, um ciclo.

## A fuga antecipada explica as interrupções?

Com o mesmo limiar, a euclidiana pode ativar a fuga mais cedo. Se o Pac-Man abandonar um corredor com comida e regressar à mesma interseção com as mesmas perceções e memória, a política determinística volta a escolher a mesma ação. Pode assim ficar preso num ciclo de decisões localmente favoráveis que impede a recolha das restantes pastilhas. Esta é a hipótese do «mínimo local». Não demonstrámos que exista um mínimo matemático nem que o ciclo seja permanente.

**Há exemplos de entrada antecipada, mas não uma tendência geral na amostra.** No modelo 1, primeira ordem, sensor a 50% e semente 6, o percurso final de 30 passos começou a repetir-se no passo 174 com a euclidiana e no 609 com Manhattan. Ambos os jogos chegaram aos 3 000 passos. O exemplo mostra uma diferença de 435 passos, mas contribui zero para a diferença no número de interrupções.

Repetimos as 571 partidas interrompidas das sementes 1 a 10, em todas as condições. Procurámos nos últimos 300 passos a repetição exata da posição, ação e total de pastilhas recolhidas, com período de 2 a 100 passos. Prolongámos a sequência para trás enquanto o padrão se manteve. O início, contado a partir de zero, refere-se ao ciclo final observado. Ciclos anteriores, mais longos ou irregulares podem escapar a este critério.

| Nos 254 pares em que ambas ficaram interrompidas | Pares |
|---|---:|
| Ciclo final começou mais cedo com a euclidiana | 33 |
| Começou no mesmo passo | 142 |
| Começou mais cedo com Manhattan | 33 |
| Sem ciclo detetado em pelo menos uma das duas partidas | 46 |

Para explicar as **64 interrupções adicionais** importa sobretudo perceber quando muda o desfecho. Nas 100 sementes, só a euclidiana atingiu o limite em 464 pares e só Manhattan em 400. Na amostra de dez sementes detetámos ciclos finais em 31 das 35 interrupções exclusivas da euclidiana e em 24 das 28 exclusivas de Manhattan. Os ciclos são frequentes em ambos os grupos. Estes dados não permitem atribuir o saldo de 64 à entrada mais cedo num ciclo.

## Porque aumentaram as mortes?

Nos 9 000 pares houve 3 241 mortes com ambas as métricas, 414 apenas com a euclidiana e 268 apenas com Manhattan. A diferença líquida de 146 concentra-se na primeira ordem (+148 mortes, contra −2 na segunda). **Só na primeira ordem com o sensor a 50%, a euclidiana registou 401 mortes e Manhattan 275**, uma diferença de 126. Os modelos 2 e 5 contribuíram com 39 e 42 dessas mortes adicionais, respetivamente.

Repetimos as 682 partidas em que apenas uma métrica perdeu. Na decisão fatal, mantivemos a posição, a memória e a crença do HMM e trocámos apenas a distância usada na audição. Verificámos se o movimento alternativo evitaria a colisão nesse turno. A posição real do fantasma foi usada exclusivamente na avaliação.

| Partidas em que apenas uma métrica perdeu | Só a euclidiana perdeu | Só Manhattan perdeu |
|---|---:|---:|
| Todas as condições | 414 | 268 |
| Pac-Man entrou na célula do fantasma | 388 | 244 |
| Fantasma avançou para a célula do Pac-Man | 26 | 24 |
| Trocar a métrica na última decisão evitaria a colisão | 97 | 26 |
| **Primeira ordem, sensor a 50%** | **173** | **47** |
| Dessas, trocar a métrica evitaria a colisão | 76 | 1 |

**Uma fuga pode aproximar o Pac-Man do perigo real.** No modelo 2, primeira ordem, sensor a 50% e semente 9, o Pac-Man estava em (26, 25). A posição mais provável do fantasma era (23, 23), o que gerou um alerta à esquerda com a euclidiana (√13 ≈ 3,61, dentro do limiar 4). Com Manhattan, a distância era 5. O Pac-Man subiu diretamente para o fantasma em (26, 24). Com Manhattan no mesmo estado teria evitado essa colisão. Na partida completa com Manhattan venceu, embora as decisões já tivessem divergido oito passos antes da morte.

Na primeira ordem a 50%, a posição mais provável estava errada na decisão fatal em todos os 173 casos exclusivos da euclidiana **e também nos 47 exclusivos de Manhattan**. O erro de localização, por si só, não explica a diferença. O que distingue os grupos é a frequência com que a distância muda a ação fatal perante essa estimativa errada (76 em 173 contra 1 em 47). Nos 76 casos, o próprio Pac-Man avançou para a célula ocupada pelo fantasma.

Evitar uma colisão imediata não garante a vitória. Em 367 das 414 mortes exclusivas da euclidiana, a primeira diferença de ação ou memória surgiu mais de dez passos antes da morte. As trajetórias podem alterar as observações seguintes. Por isso, não podemos atribuir todas as mortes adicionais à última decisão nem extrapolar o efeito para todos os modelos.

### Reprodução do diagnóstico

Executar `python -B -m testes.diagnostico_distancias` na raiz do projeto. O [programa](../testes/diagnostico_distancias.py) verificou o desfecho, a duração, a pontuação e as pastilhas de cada uma das [1 253 repetições](../testes/diagnostico_distancias.jsonl) face às campanhas originais. Estas repetições não aumentam o número de jogos da comparação.

## Reprodução e controlos

- Base Manhattan do [commit 5f58f87](https://github.com/Dudatic/TP2_AAI/commit/5f58f8747dfa0c973fcd3b981e9ed0f1f752fe8d). Verificou-se a integridade do ficheiro original e repetiu-se a semente 1 nas 90 condições. Todos os campos de desempenho coincidiram.
- Nova campanha com a mesma lista de 100 sementes (1 a 100), mapa `originalClassic-single-ghost.txt`, Blinky, política de fantasma assustado, três bits de memória, regras, limiares e limite de passos. Cada métrica tem 9 modelos × 2 ordens × 5 precisões × 100 sementes. Os jogos de controlo não são somados à campanha.
- Os [dados Manhattan](../testes/campanha_tp2_9000.jsonl) e os [dados euclidianos](../testes/campanha_euclidiana_9000.jsonl) estão separados. A [comparação](../testes/comparar_distancias.py) rejeita combinações repetidas ou em falta. As tabelas são descritivas. As mesmas sementes são reutilizadas e os 9 000 pares não representam 9 000 sementes independentes.

Comandos na raiz do projeto. O primeiro repete a campanha para um ficheiro novo. O segundo valida e compara os dois ficheiros oficiais. Os três últimos reproduzem os exemplos da tabela.

```powershell
python -B -m testes.campanha testes/repeticao_euclidiana.jsonl --metric euclidean --workers 6
python -B -m testes.comparar_distancias
python -B -m testes.divergencia_distancias --model 3 --accuracy 0.25 --seeds 9 30
python -B -m testes.divergencia_distancias --model 8 --accuracy 0.25 --seeds 54
python -B -m testes.divergencia_distancias --model 8 --accuracy 0.50 --seeds 87
```
