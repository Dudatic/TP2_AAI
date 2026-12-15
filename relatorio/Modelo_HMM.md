# Modelo de localização do fantasma

## Estados e observações

O estado oculto $X_t$ representa a posição do Blinky no instante $t$. No mapa de avaliação existem 284 células transitáveis. A grelha define os movimentos legais e as paredes. O sensor devolve uma leitura $O_t$ a cada passo. O filtro atribui probabilidade $p$ à leitura da célula verdadeira e distribui $1-p$ uniformemente pelas restantes células transitáveis. Para $S$ células, cada leitura incorreta tem probabilidade $(1-p)/(S-1)$ dado o estado verdadeiro.

Como a posição inicial é considerada desconhecida, a crença inicial é uniforme. A política do Pac-Man recebe a primeira leitura antes de o Blinky se mover, por isso o filtro corrige primeiro essa crença. A partir do passo seguinte, projeta a distribuição anterior pelo modelo de transição, multiplica cada massa pela verosimilhança da leitura nesse estado e divide pela soma para normalizar.

## Transição e previsão

Na **1.ª ordem**, a transição depende da célula atual. A probabilidade de movimento é repartida igualmente pelas saídas legais. A previsão para a célula $j$ soma a contribuição de cada célula $i$, multiplicando a crença atual $b_t(i)$ pela probabilidade de transição $T_{ij}$.

$$
\widehat b_{t+1}(j)=\sum_i b_t(i)\,T_{ij}.
$$

Na **2.ª ordem**, a crença é mantida sobre pares $(i,j)$, em que $i$ é a célula anterior e $j$ a atual. O próximo movimento forma $(j,k)$. Quando há uma alternativa, a transição exclui voltar imediatamente a $i$, seguindo a regra comum de movimento dos fantasmas. Num beco, permite o regresso. Na primeira deslocação, o modelo reparte a massa pelas saídas legais para construir os pares. A leitura é avaliada pela célula atual de cada par. Somando as probabilidades dos pares que terminam em $j$, obtém-se a crença por célula usada no mapa de calor.

Em ambas as ordens, a previsão para a próxima jogada é uma aplicação adicional da transição à crença atual antes de chegar outra leitura. Esta separação permite ao agente consultar a probabilidade de o Blinky já estar numa célula de destino e a probabilidade de lá chegar depois de se mover.

## Validação do filtro

Num corredor A–B–C, com toda a massa em B, a 1.ª ordem atribui 50% a A e 50% a C. A 2.ª ordem distingue as duas trajetórias. O par $(A,B)$ prevê C e o par $(C,B)$ prevê A. No beco, o par $(B,A)$ prevê o regresso a B. Estes casos foram testados com leituras controladas.

## Reaparecimento

Um incremento de pelo menos 10 pontos entre decisões indica uma captura. O filtro elimina a distribuição anterior, incluindo os pares de posições, e recomeça antes de incorporar a nova observação.

A colisão pode ocorrer antes ou depois do movimento do fantasma. Como o instante não é observado, atribuímos metade da probabilidade ao ponto inicial e repartimos a outra metade pelas saídas legais desse ponto. Esta ponderação é uma hipótese de modelação. A [análise da crença](Evolucao_Crenca.md) inclui duas capturas em que a posição real era um dos vizinhos.

## Evidência experimental

### Distância auditiva e decisão

O filtro fornece uma distribuição sobre células. A perceção auditiva extrai a célula mais provável e calcula o seu deslocamento relativo ao Pac-Man. Na [comparação das métricas](Comparacao_Distancias.md), a distância de Manhattan soma os deslocamentos absolutos e a euclidiana calcula a hipotenusa, sem arredondar. A direção continua a ser a do eixo dominante. Se os dois módulos forem iguais, a perceção sinaliza ambos os eixos. Um risco previsto de pelo menos 0,5 numa célula adjacente mantém o aviso de distância 1.

Esta escolha só afeta a interpretação da estimativa. Fixando o estado inicial e a sequência de observações e reinicializações, as duas métricas produzem a mesma crença e previsão. Durante uma partida, ações diferentes podem modificar o percurso do fantasma e a sequência de observações recebida.

### Testes e resultados

- [Comparação das previsões com leituras idênticas](Previsoes_Pareadas.md) para isolar o efeito da ordem do filtro.
- [Resultados das 9 000 partidas](Resultados_TP2_9000.md) para comparar os nove modelos e as cinco precisões.
- [Testes de regressão](../testes/teste_restricoes.py) para validar a reinicialização, a memória e a separação entre visão e audição.

Referência teórica para a defesa — Aula 3, *Uncertain Knowledge and Reasoning with Temporal Dimension*, slides 9–11, 17–23 e 32–35.
