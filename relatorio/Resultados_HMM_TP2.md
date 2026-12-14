# Resultados do HMM sem modelos TP1

## Metodologia

Este relatório avalia só o agente `baseline` do HMM do TP2. Não usa as nove políticas do TP1 nem o desempate de exploração `visits`. Compara o mesmo agente com filtro de 1.ª ordem e de 2.ª ordem. Cada ordem foi corrida no mapa oficial `maps/originalClassic-single-ghost.txt`, contra Blinky, com 100 sementes (10–109), sete precisões do sensor e limite de 1 000 passos. São 100 partidas por precisão e ordem, 700 por ordem e **1 400 no total**. As sementes são as mesmas nas duas ordens, mas as trajetórias podem divergir porque as políticas escolhem ações diferentes.

Para a ordem 1, a previsão do HMM foi otimizada para percorrer apenas as transições legais não nulas, em vez de percorrer a matriz densa inteira. Isto não altera a distribuição: a previsão esparsa foi comparada com a multiplicação densa e deu valores idênticos; os seis testes existentes do HMM também passaram.

`--sensor-accuracy` recebe precisão, isto é, probabilidade de a leitura estar correta. A taxa de erro é `1 − precisão`. A grelha interna por erro é 10%, 30%, 50%, 70% e 90%, equivalente a precisão 0.90, 0.70, 0.50, 0.30 e 0.10. A grelha formal por acerto é 10%, 25%, 50%, 75% e 90%, equivalente a precisão 0.10, 0.25, 0.50, 0.75 e 0.90. A união das grelhas tem sete precisões; os níveis 0.10, 0.50 e 0.90 são partilhados.

Comandos usados, a partir de `TP2_AAI`:

```bash
python -B -m testes.demonstrar_fuga --policy baseline --order 1 --iterations 100 --seed-start 10 --sensor-accuracy 0.1 0.25 0.3 0.5 0.7 0.75 0.9 --max-steps 1000 --version dia14-hmm-baseline-sparse-100-v1 --output testes/repeticao_hmm_baseline_ordem1_100.jsonl
python -B -m testes.demonstrar_fuga --policy baseline --order 2 --iterations 100 --seed-start 10 --sensor-accuracy 0.1 0.25 0.3 0.5 0.7 0.75 0.9 --max-steps 1000 --version dia14-hmm-baseline-100-v1 --output testes/repeticao_hmm_baseline_ordem2_100.jsonl
```

Os nomes de saída do exemplo são novos; o avaliador não substitui ficheiros existentes.

O avaliador exige nomes de saída novos. As opções antigas [avaliacao_ordem1.jsonl](../testes/avaliacao_ordem1.jsonl) e [avaliacao_ordem2.jsonl](../testes/avaliacao_ordem2.jsonl) usam `policy=visits`; são referência separada e não foram combinadas com estes resultados.

Foram validados 1 400 registos, sem duplicados. A ordem 1 teve 16 vitórias, 499 derrotas e 185 interrupções; a ordem 2 teve 37 vitórias, 304 derrotas e 359 interrupções. Dados brutos: [ordem 1](../testes/avaliacao_hmm_baseline_ordem1_100_iteracoes.jsonl) e [ordem 2](../testes/avaliacao_hmm_baseline_ordem2_100_iteracoes.jsonl).

## Grelha interna por taxa de erro

Cada linha resume 100 partidas. A pontuação média inclui as interrupções, dividindo a soma por 100.

| Erro | Ordem HMM | Pontuação média | Vitórias | Derrotas | Interrupções |
|---:|---:|---:|---:|---:|---:|
| 10% | 1 | 231.46 | 11/100 (11%) | 38 | 51 |
| 10% | 2 | 232.87 | 12/100 (12%) | 9 | 79 |
| 30% | 1 | 227.62 | 2/100 (2%) | 64 | 34 |
| 30% | 2 | 229.82 | 6/100 (6%) | 31 | 63 |
| 50% | 1 | 228.67 | 1/100 (1%) | 79 | 20 |
| 50% | 2 | 230.54 | 9/100 (9%) | 31 | 60 |
| 70% | 1 | 229.06 | 1/100 (1%) | 90 | 9 |
| 70% | 2 | 227.10 | 3/100 (3%) | 69 | 28 |
| 90% | 1 | 227.98 | 0/100 (0%) | 90 | 10 |
| 90% | 2 | 227.78 | 2/100 (2%) | 79 | 19 |

## Grelha formal por taxa de acerto

Nos níveis 10%, 50% e 90%, os valores são os mesmos registos apresentados na grelha interna.

| Acerto | Ordem HMM | Pontuação média | Vitórias | Derrotas | Interrupções |
|---:|---:|---:|---:|---:|---:|
| 10% | 1 | 227.98 | 0/100 (0%) | 90 | 10 |
| 10% | 2 | 227.78 | 2/100 (2%) | 79 | 19 |
| 25% | 1 | 225.57 | 0/100 (0%) | 90 | 10 |
| 25% | 2 | 225.95 | 4/100 (4%) | 66 | 30 |
| 50% | 1 | 228.67 | 1/100 (1%) | 79 | 20 |
| 50% | 2 | 230.54 | 9/100 (9%) | 31 | 60 |
| 75% | 1 | 228.10 | 1/100 (1%) | 48 | 51 |
| 75% | 2 | 227.85 | 1/100 (1%) | 19 | 80 |
| 90% | 1 | 231.46 | 11/100 (11%) | 38 | 51 |
| 90% | 2 | 232.87 | 12/100 (12%) | 9 | 79 |

## Análise

No conjunto completo, a ordem 2 teve mais vitórias (37 contra 16) e menos derrotas (304 contra 499), mas também mais interrupções (359 contra 185). A pontuação média global foi muito próxima: 228.84 na ordem 2 e 228.35 na ordem 1. A diferença entre filtros aparece mais claramente na repartição entre derrota e interrupção do que na pontuação.

Por taxa de erro, a ordem 2 teve mais vitórias em todos os níveis: 12 contra 11 a 10% de erro; 6 contra 2 a 30%; 9 contra 1 a 50%; 3 contra 1 a 70%; e 2 contra 0 a 90%. Isso não significa vitória geral da ordem 2 em todos os outros indicadores: a maioria das condições de ordem 2 também teve mais interrupções.

- **70% de erro:** a ordem 2 teve 3 vitórias contra 1, mas pontuação média inferior (227.10 contra 229.06). Teve 69 derrotas e 28 interrupções, enquanto a ordem 1 teve 90 derrotas e 9 interrupções. Parte da diferença está na classificação de partidas que chegaram ao limite, não numa subida da pontuação.
- **90% de erro:** a precisão é apenas 10%. A ordem 2 conseguiu 2 vitórias contra zero e teve menos derrotas (79 contra 90), mas mais interrupções (19 contra 10) e média ligeiramente inferior (227.78 contra 227.98). Com leituras tão ruidosas, a posição estimada é fraca e quase todas as partidas acabam em derrota ou no limite.

Em algumas precisões, a ordem 2 transforma derrotas em partidas longas que atingem o limite. Por isso, não se deve chamar interrupção de vitória nem de derrota. O score também não é suficiente: uma partida pode recolher muitas pastilhas e ainda não limpar o mapa. A interpretação deve usar os três estados e a pontuação juntos.

### Decisão observada

Na ordem 1, com 90% de erro (10% de precisão), semente 12, no passo 647 havia duas saídas legais: cima e baixo. A escolha baseada só nas pastilhas era cima. O HMM atribuiu risco 0.7243 a cima e 0.0117 a baixo; como cima ultrapassou o limiar 0.5, o agente escolheu baixo. A partida terminou em derrota com 235 pontos. O caso mostra a política HMM base a priorizar uma saída estimada como segura sobre a direção de mais pastilhas. O registo está em [exemplo_decisao_hmm_baseline.json](../testes/exemplo_decisao_hmm_baseline.json).

### O que significa baseline aqui?

`baseline` é a política HMM padrão do Pac-Man: atualiza belief e prediction e escolhe uma saída segura antes de usar as pastilhas e o desempate direcional. Não é um agente TP1. `visits` acrescenta uma regra de desempate por células menos visitadas; essa variante foi deliberadamente excluída deste relatório para comparar apenas as duas ordens do HMM.

### Limitações

Cada condição tem 100 sementes, mas só foi usado um mapa oficial com um Blinky e um limite de 1 000 passos. A transição do HMM não representa por completo a perseguição do Blinky nem o seu reaparecimento longe da posição anterior. Portanto, estes números descrevem esta configuração e não garantem o mesmo ranking noutros mapas ou amostras.
