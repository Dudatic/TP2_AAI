# TP2 — Plano de sábado, 12 de dezembro de 2026

**Objetivo:** comparar a qualidade dos dois filtros com as mesmas leituras, perceber por que razão o Pac-Man entra em ciclos e fechar a versão a avaliar no domingo.

## 0. Juntos — fixar a referência

- [x] Anotar o commit de referência e começar com o mapa oficial de um fantasma, sensor a 50% e sementes 10 e 11. Usar até 1 000 passos quando estiverem a diagnosticar o ciclo. Commit de referência: `8bbca42f2d01a33a3d076c27a1a7d8512bf33d33`.
- [x] Repetir os comandos abaixo e guardar a saída. A demonstração aceita `--order`; para o ciclo da 2.ª ordem usar semente 10 e limite de 1 000 passos.

```powershell
python -B -m unittest -v testes.teste_hmm
python -B -m testes.teste_fuga_crencas
python -B -m testes.demonstrar_fuga --seeds 10 11 --max-steps 1000
python -B -m testes.demonstrar_fuga --seeds 10 --max-steps 1000 --order 2
```

| Referência já observada | O que procurar |
|---|---|
| 1.ª ordem, semente 11, 50% | No passo registado como 516, a decisão mudou de `up` para `down`. O risco de `up` era 0,6333. |
| 2.ª ordem, semente 10, 50% | A partida foi interrompida aos 1 000 passos com 218 pontos. Nos últimos 150 passos, repetiu um percurso de 30 passos sem aumentar a pontuação. |

**Saída repetida em 12/12:** 1.ª ordem, semente 10: derrota, 512 passos, 218 pontos; semente 11: derrota, 518 passos, 218 pontos. Na semente 11, passo 516, saídas `up/down`, riscos `up=0,6332782588567364`, `down=8,461548612493203e-20`; escolha só por pastilhas `up`, escolha do agente `down`. 2.ª ordem, semente 10: interrupção no limite de 1 000 passos, 218 pontos; no passo 511, saídas `left/right`, riscos `left=0,9999875137326957`, `right=2,105158722397174e-31`; escolha só por pastilhas `left`, escolha do agente `right`.

## 1. Duarte — comparar os filtros

### 1.1. Gravar uma trajetória e reutilizá-la

1. Recolher uma trajetória no mapa oficial com o Pac-Man em `random_walk`, usando a política habitual do Blinky. Guardar a ordem de `valid_positions`, a semente, a precisão do sensor e, em cada passo, o índice da **mesma leitura** que o sensor produziu e a posição real do fantasma no instante em que foi feita.
2. Gerar cada leitura uma única vez. Repetir a sequência nos dois filtros, começando com o mesmo prior e sem voltar a chamar ao sensor. A posição real entra exclusivamente no cálculo das métricas. A mudança de ordem do filtro não pode alterar as ações, a trajetória ou as leituras desta comparação.
3. Marcar um trecho de corredor e um de cruzamento. Identificar os passos em que o fantasma reaparece. Conservar esses passos no registo para explicar o efeito do reaparecimento nas previsões.

**Trajetória recolhida para reutilização:** `testes/trajectory_seed10.json`, gerada por `python -B -m testes.gravar_trajetoria --seed 10 --sensor-accuracy 0.5 --max-steps 1000 --output testes/trajectory_seed10.json`. Usa o mapa oficial de um fantasma, `random_walk` para o Pac-Man e `blinky_agent` para o fantasma. A partida terminou em derrota ao passo 433, com 196 pontos. O ficheiro guarda as 284 posições válidas na ordem do vetor, a semente e precisão, e para cada um dos 433 passos o índice da leitura única e a posição real do Blinky no instante dessa leitura. Foi verificado que existe uma observação por passo e que todos os índices pertencem à ordem gravada.

**Trechos classificados:** `python -B -m testes.analisar_trajetoria --trajectory testes/trajectory_seed10.json --output testes/trajectory_analysis_seed10.json`. Corredor: passos 109–120, de `(22,17)` a `(24,22)`, com grau de saída 2 nas células. Cruzamento: passos 28–34, de `(13,13)` a `(15,11)`, com grau de saída 3. Reaparecimento: no passo 124, Blinky salta de `(22,23)` para `(12,13)`, a uma célula da posição inicial `(13,13)`; distância Manhattan 20 confirma teleporte/respawn com um movimento feito a partir da posição inicial antes da leitura. A leitura desse passo foi o índice 192, que corresponde a `(21,18)`, portanto o sensor estava incorreto nesse passo. Os trechos e o evento estão em `testes/trajectory_analysis_seed10.json`.

**Replay fixo concluído:** `python -B -m testes.reproduzir_filtros --trajectory testes/trajectory_seed10.json --output testes/filter_replay_seed10.json`. O script consome os mesmos 433 índices nos dois filtros, parte de prior uniforme comum e não chama o sensor nem produz ações ou uma nova trajetória. As posições reais são consultadas só para as métricas. Erro máximo de normalização: `1,10e-14` (1.ª ordem) e `2,22e-14` (2.ª ordem). Probabilidade média na posição real atual: `0,4847` e `0,6740`, respetivamente (433 passos). Probabilidade média predita para a posição real seguinte: `0,2277` e `0,5890` (432 passos).

| Semente | Ordem | Média de `belief[posição_real_t]` | Passos | Média de `prediction[posição_real_t+1]` | Passos | Erro máximo de normalização |
|---:|---:|---:|---:|---:|---:|---:|
| 10 | 1 | 0,484727 | 433 | 0,227699 | 432 | 1,10e-14 |
| 10 | 2 | 0,6739998 | 433 | 0,589035 | 432 | 2,22e-14 |

**Exemplos pedidos (distribuições completas/top estados em `testes/filter_replay_seed10.json`):**

1. **A direção anterior muda a previsão, passo 30.** Leitura índice `125` = `(14,12)`; posição real atual `(14,12)`, próxima `(13,12)`. A crença de pares atribui massa `0,49824` a cada história `(13,12)→(14,12)` e `(14,13)→(14,12)`. Condicionada à primeira direção anterior, a previsão distribui `0,5` por `(14,11)` e `0,5` por `(14,13)`. Condicionada à segunda, distribui `0,5` por `(14,11)` e `0,5` por `(13,12)`. A distância L1 entre previsões condicionais é `1`; a 2.ª ordem agregada prevê a posição real seguinte com `0,24912` (a 1.ª ordem atribui `0,33184`). Isto mostra concretamente o efeito da direção anterior.
2. **Caso em que a 2.ª ordem não melhora, passo 212.** Leitura índice `133` = `(12,13)`; posição real atual `(12,13)`, próxima `(13,13)`; a leitura seguinte foi o índice `117` = `(16,11)`. A previsão da 1.ª ordem atribui `0,497886` à posição real seguinte; a da 2.ª ordem atribui `3,72e-12`. A 1.ª ordem coloca `(11,13)` e `(13,13)` no topo (`0,50140` e `0,49789`); a 2.ª ordem concentra a massa sobretudo em `(18,1)`, `(6,23)` e `(1,24)`. Neste passo, a 2.ª ordem é claramente pior.

**Efeito do reaparecimento na previsão, passo 123→124:** antes da leitura do passo 124, o Blinky salta de `(22,23)` para `(12,13)` (distância Manhattan 20, célula junto ao início). Depois da leitura do passo 123, ambos os filtros atribuíam probabilidade praticamente nula à célula reaparecida: `3,26e-88` na 1.ª ordem e `1,86e-116` na 2.ª. O modelo de transição só permite movimentos entre células adjacentes, portanto não prevê o respawn. No passo 124, o sensor leu índice `192` = `(21,18)`, incorretamente; após essa leitura, a crença na posição real continuou praticamente nula. O evento, a leitura e as distribuições previstas estão também em `testes/filter_replay_seed10.json` e `testes/trajectory_analysis_seed10.json`.

### 1.2. Medir a qualidade da estimativa

1. No passo `t`, guardar `belief[posição_real_t]`. Para a previsão feita em `t`, usar a posição real registada na leitura de `t+1`. O último passo só entra na métrica da crença atual.
2. Confirmar que os vetores estão normalizados em cada passo. Calcular por ordem e por semente a probabilidade média atribuída à posição real atual e à posição real seguinte. Guardar o número de passos usados em cada média.
3. Guardar dois exemplos concretos com passo, leitura, posições reais e distribuições. Procurar um caso em que a direção anterior modifique a previsão e um em que a 2.ª ordem erre ou não melhore. Se o efeito só aparecer no corredor controlado, registar isso.

**Verificação independente:** a recolha com semente 10 reproduziu os 433 passos e as 284 posições válidas. A classificação dos trechos e o replay coincidiram com os JSON guardados. O replay passou com o sensor e o motor impedidos de correr, e os erros de normalização ficaram abaixo de `1e-12`.

**Entrega:** comando para gravar e repetir a comparação, trajetória utilizada, tabela das métricas e os dois exemplos explicados.

## 2. Colega — diagnosticar o ciclo e preparar o lote

### 2.1. Encontrar a primeira decisão que repete o percurso

1. Repetir a 2.ª ordem com semente 10 e sensor a 50%. Registar por passo a célula do Pac-Man, a direção anterior, as saídas legais, o risco de cada saída, a pontuação de pastilhas por saída, a ação e o score.
2. Encontrar onde o percurso de 30 passos volta à mesma situação sem progresso. Inspecionar pelo menos uma decisão de cruzamento dentro desse percurso. Distinguir se a alternativa foi excluída pelo risco, perdeu pela pontuação de pastilhas ou perdeu no desempate.
3. Mostrar o excerto da trajetória e a decisão encontrada ao Duarte antes de mudar a estratégia.

**Diagnóstico atual, sem alterar a estratégia:** repetir com `python -B -m testes.diagnosticar_ciclo --seed 10 --sensor-accuracy 0.5 --max-steps 1000 --output testes/cycle_order2_seed10.json`. O registo encontra o ciclo da 2.ª ordem a partir do passo 569: período de 30 passos repetido duas vezes sem o score sair de 218. No cruzamento do passo 581, posição `(9,5)`, saídas legais `left/right/down`, riscos `left≈0`, `right=0,499999999922`, `down≈0`, e pontuação de pastilhas `(0,0)` em todas. Todas as saídas são seguras pelo limiar; com rumo `left`, o desempate `front, right, left, behind` escolhe `left`. Portanto, neste exemplo o ciclo vem do desempate determinístico sem pastilhas, não de uma saída ser rejeitada pelo risco ou perder pontuação. O trace completo, com score e riscos em cada passo, está em `testes/cycle_order2_seed10.json`; este excerto fica preparado para revisão antes de qualquer alteração da estratégia.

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

**Variante implementada:** `visits` favorece a saída menos visitada desde a última pastilha quando as candidatas empatam sem pastilhas visíveis. A filtragem por risco, a pontuação das pastilhas e o desempate por direção continuam a controlar a escolha nos restantes casos. `baseline` continua a ser a predefinição.

**Validação:** passaram os seis testes do HMM, os nove cenários de fuga, o teste do desempate por visitas e o teste de fecho da janela. O comando abaixo corre as duas estratégias com a mesma ordem, sementes, precisão e limite. Usar um novo nome de ficheiro para cada execução.

```powershell
python -B -m unittest -v testes.teste_hmm
python -B -m testes.teste_fuga_crencas
python -B -m testes.demonstrar_fuga --order 2 --policy baseline visits --seeds 10 11 --sensor-accuracy 0.5 --max-steps 1000 --version a20abca-visits-v1 --output testes/comparacao_50.jsonl
```

| Semente | Estratégia, 2.ª ordem | Pontos | Pastilhas | Passos | Resultado | Maior intervalo sem pastilhas |
|---:|---|---:|---:|---:|---|---:|
| 10 | `baseline` | 218 | 206 | 1 000 | Interrompida pelo limite | 524 |
| 10 | `visits` | 249 | 233 | 740 | Vitória | 129 |
| 11 | `baseline` | 218 | 206 | 1 000 | Interrompida pelo limite | 524 |
| 11 | `visits` | 224 | 212 | 552 | Derrota | 69 |

Na semente 10, o primeiro desvio ocorreu no passo 525, no cruzamento `(15, 25)`. Nenhuma saída tinha pastilhas visíveis. A direita foi excluída pelo risco de 1. Entre as duas saídas seguras, a base seguiu para a esquerda e a variante preferiu subir. A base entrou no ciclo de 30 passos a partir do passo 569. O diagnóstico da variante não encontrou um percurso sem progresso repetido no intervalo de períodos testado (2 a 60 passos).

Na 1.ª ordem, a comparação com as mesmas sementes deu resultados idênticos para as duas estratégias. Ambas perderam com 218 pontos, aos 512 passos na semente 10 e aos 518 na semente 11. A variante `visits` segue para a avaliação da 2.ª ordem com mais sementes e precisões, com `baseline` como referência.

O lote foi validado com duas sementes nas cinco precisões e um limite de dois passos. O ficheiro tinha dez linhas e classificou todas as interrupções com o motivo `step_limit`. A renderização também foi verificada durante oito passos com o controlador de vídeo sem janela.

**Configuração para domingo:** usar `visits` nas duas ordens para comparar os filtros com a mesma política de movimento. A referência `baseline` continua disponível para comparar estratégias. Usar o mapa oficial, sementes 10 a 19 e limite de 1 000 passos para todas as condições. Depois do commit da versão a avaliar, correr a partir da raiz:

```powershell
$tp2Version = git rev-parse --short HEAD
python -B -m testes.demonstrar_fuga --order 1 --policy visits --seeds 10 11 12 13 14 15 16 17 18 19 --sensor-accuracy 0.1 0.25 0.5 0.75 0.9 --max-steps 1000 --version $tp2Version --output testes/avaliacao_ordem1.jsonl
python -B -m testes.demonstrar_fuga --order 2 --policy visits --seeds 10 11 12 13 14 15 16 17 18 19 --sensor-accuracy 0.1 0.25 0.5 0.75 0.9 --max-steps 1000 --version $tp2Version --output testes/avaliacao_ordem2.jsonl
```

Cada ficheiro JSONL guarda 50 partidas oficiais. A consola resume, por precisão, vitórias, derrotas, interrupções, pontuação média e taxa de vitórias. A média e a taxa usam **todas as partidas iniciadas** como denominador. As interrupções ficam identificadas em separado e mantêm a pontuação que tinham no momento da interrupção. Os cenários controlados ficam fora dos ficheiros e dos resumos.

**Entrega:** diagnóstico reproduzível, resultado da comparação da estratégia candidata, teste da mudança e comando do lote com um exemplo de saída.

## 3. Fecho em conjunto

- [x] A comparação dos filtros foi repetida com a mesma trajetória. A crença atual usa 433 passos e a previsão usa 432.
- [x] Há evidência de onde o ciclo começa e do que acontece com a mudança experimentada.
- [x] Todos os testes passam e o teste de fecho da janela devolve `interrupted` sem executar mais um passo.
- [x] Foram registados a política, as ordens a avaliar, as sementes, o limite de passos e o tratamento das interrupções para o lote.
