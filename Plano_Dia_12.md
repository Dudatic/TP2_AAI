# TP2 — Plano de sábado, 12 de dezembro de 2026

**Objetivo:** comparar a qualidade dos dois filtros com as mesmas leituras, perceber por que razão o Pac-Man entra em ciclos e fechar a versão a avaliar no domingo.

## 0. Juntos — fixar a referência

- [ ] Anotar o commit de referência e começar com o mapa oficial de um fantasma, sensor a 50% e sementes 10 e 11. Usar até 1 000 passos quando estiverem a diagnosticar o ciclo.
- [ ] Repetir os comandos abaixo e guardar a saída. A demonstração atual corre a **1.ª ordem**. Para repetir o ciclo da 2.ª ordem, executar o motor com `pacmanHMM` configurado com `order=2`, semente 10 e limite de 1 000 passos.

```powershell
python -B -m unittest -v teste_hmm
python -B teste_fuga_crencas.py
python -B demonstrar_fuga.py --seeds 10 11 --max-steps 1000
```

| Referência já observada | O que procurar |
|---|---|
| 1.ª ordem, semente 11, 50% | No passo registado como 516, a decisão mudou de `up` para `down`. O risco de `up` era 0,6333. |
| 2.ª ordem, semente 10, 50% | A partida foi interrompida aos 1 000 passos com 218 pontos. Nos últimos 150 passos, repetiu um percurso de 30 passos sem aumentar a pontuação. |

## 1. Duarte — comparar os filtros

### 1.1. Gravar uma trajetória e reutilizá-la

1. Recolher uma trajetória no mapa oficial com o Pac-Man em `random_walk`, usando a política habitual do Blinky. Guardar a ordem de `valid_positions`, a semente, a precisão do sensor e, em cada passo, o índice da **mesma leitura** que o sensor produziu e a posição real do fantasma no instante em que foi feita.
2. Gerar cada leitura uma única vez. Repetir a sequência nos dois filtros, começando com o mesmo prior e sem voltar a chamar ao sensor. A posição real entra exclusivamente no cálculo das métricas. A mudança de ordem do filtro não pode alterar as ações, a trajetória ou as leituras desta comparação.
3. Marcar um trecho de corredor e um de cruzamento. Identificar os passos em que o fantasma reaparece. Conservar esses passos no registo para explicar o efeito do reaparecimento nas previsões.

### 1.2. Medir a qualidade da estimativa

1. No passo `t`, guardar `belief[posição_real_t]`. Para a previsão feita em `t`, usar a posição real registada na leitura de `t+1`. O último passo só entra na métrica da crença atual.
2. Confirmar que os vetores estão normalizados em cada passo. Calcular por ordem e por semente a probabilidade média atribuída à posição real atual e à posição real seguinte. Guardar o número de passos usados em cada média.
3. Guardar dois exemplos concretos com passo, leitura, posições reais e distribuições. Procurar um caso em que a direção anterior modifique a previsão e um em que a 2.ª ordem erre ou não melhore. Se o efeito só aparecer no corredor controlado, registar isso.

**Entrega:** comando para gravar e repetir a comparação, trajetória utilizada, tabela das métricas e os dois exemplos explicados.

## 2. Colega — diagnosticar o ciclo e preparar o lote

### 2.1. Encontrar a primeira decisão que repete o percurso

1. Repetir a 2.ª ordem com semente 10 e sensor a 50%. Registar por passo a célula do Pac-Man, a direção anterior, as saídas legais, o risco de cada saída, a pontuação de pastilhas por saída, a ação e o score.
2. Encontrar onde o percurso de 30 passos volta à mesma situação sem progresso. Inspecionar pelo menos uma decisão de cruzamento dentro desse percurso. Distinguir se a alternativa foi excluída pelo risco, perdeu pela pontuação de pastilhas ou perdeu no desempate.
3. Mostrar o excerto da trajetória e a decisão encontrada ao Duarte antes de mudar a estratégia.

### 2.2. Comparar uma mudança de cada vez

| Hipótese | Experiência |
|---|---|
| O desempate volta a escolher uma saída já percorrida quando não há pastilhas à vista | Entre saídas igualmente adequadas pelo risco e sem pastilhas visíveis, experimentar preferir a que leva à célula menos visitada desde a última pastilha. |
| Há pastilhas por recolher, mas nenhuma em linha reta nas saídas seguras | Experimentar procurar o caminho mais curto para uma pastilha pelas células transitáveis e usar a sua primeira direção se for uma saída segura. Avaliar esta hipótese depois de medir a anterior. |

1. Começar pela hipótese que o diagnóstico sustenta. Definir o caso de teste antes da alteração e guardar o resultado da estratégia atual.
2. Repetir os testes de perigo só na crença, perigo só na previsão, cruzamento, beco e duas saídas perigosas. Numa variante de exploração, acrescentar um teste que confirme que a saída menos visitada continua a ser rejeitada quando o risco a torna perigosa e existe uma alternativa segura.
3. Correr a estratégia atual e a candidata nas mesmas sementes, mapa, ordem, precisão e limite de passos. Comparar pontuação, passos, resultado e extensão do ciclo sem recolher pastilhas. Fazer uma partida visual curta para confirmar onde muda o percurso.

### 2.3. Deixar o lote de domingo pronto

1. Preparar um comando que aceite a ordem, a precisão do sensor, as sementes e o limite de passos. Fazer uma execução curta com as sementes 10 e 11 para confirmar o formato.
2. Guardar por partida o commit ou versão, ordem, precisão, semente, pontuação, passos e estado (`victory`, `defeat` ou `interrupted`). Registar o motivo de interrupção quando estiver disponível.
3. Usar as mesmas sementes entre variantes e guardar os resultados brutos. A avaliação de domingo pede **pelo menos 10 partidas** para cada precisão de 10%, 25%, 50%, 75% e 90%, por agente apresentado. Deixar explícito como as interrupções serão contabilizadas nos resultados.

**Entrega:** diagnóstico reproduzível, resultado da comparação da estratégia candidata, teste da mudança e comando do lote com um exemplo de saída.

## 3. Fecho em conjunto

- [ ] Conseguem repetir a comparação dos filtros com a mesma trajetória e distinguir os resultados da crença atual dos da previsão.
- [ ] Há evidência de onde o ciclo começa e do que acontece com a mudança experimentada.
- [ ] Todos os testes passam e o teste de fecho da janela devolve `interrupted` sem executar mais um passo.
- [ ] Ficam fixados a política, as ordens a avaliar, as sementes, o limite de passos e o tratamento das interrupções. Se a candidata piorar a fuga ou não resolver o ciclo, registar a limitação e usar a estratégia de referência para o lote.
