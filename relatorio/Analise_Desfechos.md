# Porque é que o Pac-Man não conclui o mapa?

[Resultados por condição](Resultados_TP2_9000.md) · [9 000 jogos](../testes/campanha_tp2_9000.jsonl) · [Diagnóstico das 254 partidas do modelo 8](../testes/desfechos_m8_ordem2.jsonl)

## Texto para o relatório

Em 9 000 partidas, o Pac-Man venceu 2 756 (30,6%). Das 6 244 partidas sem vitória, 3 509 terminaram por colisão fatal (56,2%) e 2 735 atingiram o limite de 3 000 passos (43,8%). A causa dominante mudou com a precisão do sensor. Com 10% de precisão, houve 1 686 mortes e apenas quatro interrupções. Com 90%, houve 27 mortes e 1 071 interrupções. A redução das mortes não se traduziu numa subida contínua das vitórias. Com maior precisão, muitos jogos terminaram com o Pac-Man vivo e pastilhas por recolher.

O modelo 8 de segunda ordem obteve a maior taxa de vitória agregada (49,2%). Ao passar de 50% para 90% de precisão, as mortes desceram de dez para zero em 100 jogos, mas as interrupções subiram de 17 para 67 e as vitórias caíram de 73 para 33. A repetição das partidas confirmou trajetórias periódicas no final de 64 das 67 interrupções a 90%. Estes resultados apontam para uma limitação da exploração local. Mesmo quando estima corretamente a posição do fantasma, o agente pode repetir uma rota segura sem encontrar as últimas pastilhas.

## Como ler as percentagens

A taxa de vitória usa todas as partidas da condição. Para explicar a ausência de vitória, dividimos as mortes e as interrupções apenas pelo número de partidas sem vitória. Por exemplo, no modelo 8 de segunda ordem, 130 mortes em 500 jogos correspondem a 26,0% de todos os jogos e a 51,2% dos 254 jogos sem vitória. Uma interrupção não prova que o agente acabaria por perder.

| Precisão | Vitórias em 1 800 | Mortes | Interrupções | Mortes entre os jogos sem vitória | Interrupções entre os jogos sem vitória |
|---:|---:|---:|---:|---:|---:|
| 10% | 110 | 1 686 | 4 | 99,8% | 0,2% |
| 25% | 426 | 1 269 | 105 | 92,4% | 7,6% |
| 50% | 791 | 440 | 569 | 43,6% | 56,4% |
| 75% | 727 | 87 | 986 | 8,1% | 91,9% |
| 90% | 702 | 27 | 1 071 | 2,5% | 97,5% |

Cada precisão reúne nove modelos, duas ordens e as mesmas 100 sementes. A média global inclui o modelo 1, que reage ao perigo sem uma regra explícita de procura de comida e não venceu nenhum dos seus 1 000 jogos. Por isso, 30,6% descreve o conjunto de agentes testados. Para apresentar o desempenho de um agente concreto, usar a linha correspondente.

## O que se passou no modelo 8 de segunda ordem?

Repetimos as 254 partidas sem vitória. Em cada uma verificámos a coincidência do desfecho, duração, pontuação e número de pastilhas com a campanha. O diagnóstico observa a decisão depois de escolhida e não devolve a posição real à política. Estas repetições não contam como novos jogos.

| Precisão | Vitórias | Pac-Man entrou na célula do fantasma | Fantasma entrou na célula do Pac-Man | Limite de passos | Com percurso periódico no final |
|---:|---:|---:|---:|---:|---:|
| 10% | 18 | 72 | 10 | 0 | 0 |
| 25% | 62 | 35 | 1 | 2 | 2 |
| 50% | 73 | 10 | 0 | 17 | 11 |
| 75% | 60 | 2 | 0 | 38 | 22 |
| 90% | 33 | 0 | 0 | 67 | 64 |
| **Total** | **246** | **119** | **11** | **124** | **99** |

A última coluna é um subconjunto da penúltima. Procurámos o menor período entre 2 e 100 passos que explica toda a sequência final de 300 pares (posição, ação). O critério exige pelo menos três voltas. As restantes 25 interrupções podem incluir repetições mais longas ou irregulares. Uma repetição observada não prova um ciclo infinito.

### Porque morreu?

Em 119 das 130 mortes (91,5%), o Pac-Man avançou para uma célula já ocupada pelo fantasma. Nas outras 11, o fantasma alcançou o Pac-Man depois de este se mover. Em todas as 130 decisões fatais, a célula mais provável do filtro diferia da célula verdadeira. Testando externamente cada saída legal com a resposta do Blinky, havia sempre pelo menos uma opção que evitava a colisão **naquela jogada**. Isto não garante que o agente pudesse identificá-la com as perceções autorizadas ou vencer depois. O erro do máximo e a morte coincidiram, mas a regra que converte a crença em ação também pode contribuir.

- **Semente 2, sensor a 10%.** Na decisão final, o Pac-Man estava em (15, 18). Estimava o fantasma em (17, 23), a sete casas de distância Manhattan, quando este estava em (15, 19). Avançou para baixo e colidiu. Subir teria evitado o contacto imediato.
- **Semente 8, sensor a 10%.** O Pac-Man avançou de (6, 5) para (6, 6). O fantasma estava em (6, 7) e avançou para a mesma célula. Neste caso, o risco surgiu no segundo movimento. A estimativa era (9, 6).

### Porque ficou preso apesar de localizar bem o fantasma?

Nas 124 interrupções faltavam, em mediana, seis das 233 pastilhas. Em 116 jogos, o Pac-Man passou os últimos 1 000 passos ou mais sem comer. Das 99 trajetórias periódicas, 66 tinham período de 30 passos. Em 94 das 124 interrupções, o agente não viu comida em nenhuma interseção dos últimos 300 passos.

Em 56 interrupções, três condições coincidiram em todas as interseções dessa janela. Não havia comida visível, o desvio para a esquerda estava pendente e o sinal de perigo urgente estava ativo. A [regra do modelo 8](../agents.py) impede que a memória force o desvio quando há perigo a três casas ou menos. A ação base continua a poder virar à esquerda. O alerta pode, assim, impedir a intervenção da memória durante várias voltas.

**Exemplo para apresentar na defesa — semente 4, precisão de 90%.** O filtro localizou corretamente o fantasma em 2 980 das 3 000 decisões (99,3%). O Pac-Man terminou com 243 pontos e 227 pastilhas recolhidas. Passou os últimos 2 469 movimentos sem comer. Nos últimos 300 passos repetiu dez vezes uma rota de 30 movimentos. Nas 50 passagens por interseções dessa janela, o desvio estava pendente, havia alerta urgente e nenhuma saída mostrava comida. Com a mesma semente e precisão de 50%, venceu em 592 passos. As trajetórias divergem, pelo que o exemplo não demonstra que o ruído seja geralmente benéfico.

## Perguntas prováveis na defesa

**Se o sensor melhora, porque é que a taxa de vitória pode cair?**

O sensor melhora a localização. A política continua a escolher ações locais e determinísticas. Se numa volta o agente encontra as mesmas saídas, sem comida visível e com o mesmo alerta, pode repetir a decisão. Entre as 73 sementes em que o modelo 8 de segunda ordem venceu a 50%, 50 terminaram por interrupção a 90% e 23 continuaram a dar vitória. A hipótese de o ruído quebrar algumas repetições é plausível, mas não foi isolada experimentalmente.

**A segunda ordem é melhor?**

Depende da métrica. Nas decisões observadas, o acerto na localização passou de 67,5% para 91,0%. As partidas longas pesam mais nessa métrica. Ao contar jogos, a segunda ordem teve menos 477 mortes e mais 605 interrupções, dando menos 128 vitórias no conjunto dos nove agentes. No modelo 8, houve mais dez vitórias. Para separar a qualidade do filtro do comportamento da política, ver a [comparação sobre as mesmas leituras](Previsoes_Pareadas.md).

**Porque escolher 3 000 passos?**

É um limite experimental comum para impedir que um jogo sem progresso bloqueie os testes. Não é uma regra do enunciado nem um valor ótimo demonstrado. Com um corte aos 1 000 passos, 545 das vitórias observadas teriam sido interrompidas. Mesmo assim, em 2 507 das 2 735 interrupções a 3 000 passos (91,7%) houve pelo menos uma sequência de 2 000 passos sem comida. Aumentar o limite pode permitir mais vitórias, mas não corrige por si só a repetição de decisões.

**Como pode uma partida de 243 pontos não ser uma vitória?**

O motor exige recolher todas as pastilhas. As normais valem um ponto, as especiais cinco e as capturas dez. A pontuação agrega acontecimentos diferentes. Na semente 4 ainda faltavam seis pastilhas, apesar dos 243 pontos.

**O que testaria a seguir?**

Compararia a regra atual com uma variante que, em interseções sem comida, permita usar a memória para desempatar saídas igualmente seguras mesmo durante uma perseguição. Manteria o mesmo filtro, três bits, sementes e limite. A melhoria teria de reduzir interrupções sem simplesmente as transformar em mortes. Esta variante ainda não foi avaliada.

## Anexo por modelo e ordem

Cada linha contém 500 jogos. As percentagens entre parênteses usam a coluna «Sem vitória» como denominador.

| Modelo | Ordem | Vitórias | Sem vitória | Mortes | Interrupções |
|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 0 | 500 | 244 (48,8%) | 256 (51,2%) |
| 1 | 2 | 0 | 500 | 197 (39,4%) | 303 (60,6%) |
| 2 | 1 | 115 | 385 | 251 (65,2%) | 134 (34,8%) |
| 2 | 2 | 60 | 440 | 206 (46,8%) | 234 (53,2%) |
| 3 | 1 | 211 | 289 | 244 (84,4%) | 45 (15,6%) |
| 3 | 2 | 242 | 258 | 176 (68,2%) | 82 (31,8%) |
| 4 | 1 | 210 | 290 | 244 (84,1%) | 46 (15,9%) |
| 4 | 2 | 243 | 257 | 174 (67,7%) | 83 (32,3%) |
| 5 | 1 | 114 | 386 | 249 (64,5%) | 137 (35,5%) |
| 5 | 2 | 40 | 460 | 206 (44,8%) | 254 (55,2%) |
| 6 | 1 | 210 | 290 | 183 (63,1%) | 107 (36,9%) |
| 6 | 2 | 165 | 335 | 131 (39,1%) | 204 (60,9%) |
| 7 | 1 | 120 | 380 | 195 (51,3%) | 185 (48,7%) |
| 7 | 2 | 115 | 385 | 165 (42,9%) | 220 (57,1%) |
| 8 | 1 | 236 | 264 | 188 (71,2%) | 76 (28,8%) |
| 8 | 2 | 246 | 254 | 130 (51,2%) | 124 (48,8%) |
| 9 | 1 | 226 | 274 | 195 (71,2%) | 79 (28,8%) |
| 9 | 2 | 203 | 297 | 131 (44,1%) | 166 (55,9%) |

## Verificação

A campanha regista o estado final de cada partida. Uma derrota corresponde a colisão fatal no [motor](../game_engine.py). Todas as interrupções foram validadas no passo 3 000. Para reproduzir o diagnóstico aprofundado, executar `python -B -m testes.explicar_desfechos` na raiz do projeto. O [script](../testes/explicar_desfechos.py) verifica a versão da campanha e regenera apenas os [dados de diagnóstico](../testes/desfechos_m8_ordem2.jsonl). O estudo da última jogada e dos ciclos limita-se ao modelo 8 de segunda ordem. Não extrapolar essas proporções para os restantes modelos.
