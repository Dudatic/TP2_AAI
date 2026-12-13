# Modelo de localização do Blinky

## Estados e observações

O estado oculto $X_t$ representa a posição do Blinky no instante $t$. No mapa de avaliação existem 284 células transitáveis. A grelha define os movimentos legais e as paredes. O sensor devolve uma leitura $O_t$ a cada passo. O filtro atribui probabilidade $p$ à leitura da célula verdadeira e distribui $1-p$ uniformemente pelas restantes células transitáveis. Para $S$ células, cada leitura incorreta tem probabilidade $(1-p)/(S-1)$ dado o estado verdadeiro.

Como a posição inicial é considerada desconhecida, a crença inicial é uniforme. A política do Pac-Man recebe a primeira leitura antes de o Blinky se mover, por isso o filtro corrige primeiro essa crença. A partir do passo seguinte, projeta a distribuição anterior pelo modelo de transição, multiplica cada massa pela verosimilhança da leitura nesse estado e divide pela soma para normalizar.

## Transição e previsão

Na **1.ª ordem**, a transição depende da célula atual. A probabilidade de movimento é repartida igualmente pelas saídas legais. A previsão para a célula $j$ soma a contribuição de cada célula $i$, multiplicando a crença atual $b_t(i)$ pela probabilidade de transição $T_{ij}$.

$$
\widehat b_{t+1}(j)=\sum_i b_t(i)\,T_{ij}.
$$

Na **2.ª ordem**, a crença é mantida sobre pares $(i,j)$, em que $i$ é a célula anterior e $j$ a atual. O próximo movimento forma $(j,k)$. Quando há uma alternativa, a transição exclui voltar imediatamente a $i$, aproximando a regra de movimento do Blinky. Num beco, permite o regresso. Na primeira deslocação, o modelo reparte a massa pelas saídas legais para construir os pares. A leitura é avaliada pela célula atual de cada par. Somando as probabilidades dos pares que terminam em $j$, obtém-se a crença por célula usada no mapa de calor.

Em ambas as ordens, a previsão para a próxima jogada é uma aplicação adicional da transição à crença atual antes de chegar outra leitura. Esta separação permite ao agente consultar a probabilidade de o Blinky já estar numa célula de destino e a probabilidade de lá chegar depois de se mover.

## Validação do filtro

Num corredor A–B–C, com toda a massa em B, a 1.ª ordem atribui 50% a A e 50% a C. A 2.ª ordem distingue as duas trajetórias. O par $(A,B)$ prevê C e o par $(C,B)$ prevê A. No beco, o par $(B,A)$ prevê o regresso a B. Estes casos foram testados com leituras controladas.

Os dois filtros receberam também a mesma sequência gravada com semente 10 e sensor a 50%. A posição real foi usada para calcular as métricas após o filtro produzir a crença e a previsão. O primeiro indicador usa os 433 passos da sequência. O segundo usa 432 previsões, pois a última carece de uma posição real seguinte no registo.

| Probabilidade média atribuída à célula real | 1.ª ordem | 2.ª ordem |
|---|---:|---:|
| Crença sobre a posição atual | 48,47% | 67,40% |
| Previsão de um movimento | 22,77% | 58,90% |

Nesta trajetória, a 2.ª ordem atribuiu mais massa à posição real em média. Houve também passos em que fez uma previsão pior. No passo 212, a 1.ª ordem atribuiu 49,79% à posição real seguinte e a 2.ª ordem atribuiu-lhe cerca de $3{,}72\times 10^{-12}$.

## Efeito da precisão do sensor

![Crença da 2.ª ordem sobre a posição do Blinky com três precisões de sensor](../testes/mapa_calor_dia13.png)

**Figura 1.** Passo 30 da trajetória 10, com semente de sensor 10 e escala comum de 0 a 1. A caixa amarela assinala a posição real $(14,12)$. O ponto azul assinala a célula lida $(3,21)$. A imagem usa a mesma trajetória e sorteios emparelhados para gerar sequências de leituras às três precisões.

Nesse instante, o sensor errou nas três condições. A posição real foi a mais provável nos três painéis, com **12,76%** a 10% de precisão e **aproximadamente 50%** a 50% e 90%. Nas duas últimas condições, a crença concentrou-se em duas células próximas. O exemplo mostra que o filtro consegue manter a massa em posições coerentes com a trajetória recente, mesmo perante uma leitura errada. É uma observação sobre um passo. Os resultados das 100 partidas estão na avaliação do agente.

## Limitações

A 2.ª ordem modela a influência da última direção, mas o Blinky também escolhe movimentos em função da posição do Pac-Man. O modelo usa apenas as posições do próprio fantasma para definir a transição. Outra limitação é o reaparecimento. Entre os passos 123 e 124, o Blinky mudou de $(22,23)$ para $(12,13)$, um salto de distância Manhattan 20. A previsão anterior dos dois filtros atribuía massa praticamente nula à célula de chegada porque o modelo descreve movimentos locais. Uma leitura incorreta nesse passo dificultou a recuperação da estimativa.

**Material de apoio.** [Replay da trajetória](../testes/filter_replay_seed10.json) e [metodologia e avaliação do dia 13](../Plano_Dia_13.md). Referência teórica para a defesa: Aula 3, *Uncertain Knowledge and Reasoning with Temporal Dimension*, slides 9–11, 17–23 e 32–35.
