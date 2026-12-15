# TP2 — Decisões, restrições e protocolo experimental

Atualizado em 14/12/2026. Base analisada em `main`, commit `bcefa62`. Consultar antes de mexer no código, lançar experiências ou escrever o relatório. Este documento regista o que foi acordado até agora. Os planos diários e os resultados anteriores estão no histórico do Git. Atualizar este guia quando uma decisão mudar.

**Objetivo** — Adaptar os nove agentes do TP1 para comer todas as pastilhas e evitar um único fantasma através de perceções construídas sobre um HMM. Comparar a primeira e a segunda ordem com 100 sementes por condição. Discutir novos agentes só depois de validar a adaptação.

### Onde encontrar os ficheiros importantes

- **Experiência de distância auditiva** — [análise para a defesa](relatorio/Comparacao_Distancias.md), [tabelas por condição](relatorio/Tabelas_Distancias.md) e [dados da euclidiana](testes/campanha_euclidiana_9000.jsonl). O conjunto de referência de Manhattan é o da branch `tp-v2`, commit `5f58f87`. Os restantes diagnósticos originais do relatório referem-se a Manhattan.

- **Defesa** — [Análise dos desfechos](relatorio/Analise_Desfechos.md) com a distribuição das partidas sem vitória, exemplos de colisões e ciclos e perguntas para a defesa. O diagnóstico adicional usa `python -B -m testes.explicar_desfechos`.

- **Execução** — `pacman.py`, `agents.py`, `pacman_perceptions.py`, `game_engine.py`, `images/` e `maps/`.
- **Relatório** — [modelo matemático](relatorio/Modelo_HMM.md), [resultados dos 9 000 jogos](relatorio/Resultados_TP2_9000.md), [evolução da crença](relatorio/Evolucao_Crenca.md) e [comparação das previsões](relatorio/Previsoes_Pareadas.md). São materiais de apoio ao relatório final de até 10 páginas.
- **Testes** — `testes/teste_*.py` para regressões e [campanha validada](testes/campanha_tp2_9000.jsonl) para os dados. A trajetória `trajectory_seed10.json` é um exemplo de diagnóstico com pontuação por passo e não integra a campanha.
- **Referências** — o PDF é o enunciado e `agents_tp1.py` preserva os modelos originais para comparação. Não são dependências do jogo.

## 1. Fontes e âmbito

- [Enunciado do TP2](Project%202.pdf), pp. 2–5 para implementação e experiências, p. 6 para desafio extra e entrega. O PDF do ZIP original é idêntico ao do projeto.
- Código original do professor em `Project 2.zip` (material externo), usado para conferir o motor, o sensor, as políticas dos fantasmas e a ordem de execução.
- [TP1 na revisão consultada](https://github.com/Dudatic/TP1-AAI/tree/a003e76) e [cópia dos agentes](agents_tp1.py). O enunciado do TP1 exige comportamento determinístico na secção 3.1. As sementes do TP1 são 1 a 100 inclusive.
- Slides da cadeira (material externo). PPT 1, slides 29–31 e 34–40 sobre agentes reativos, perceções e regras. PPT 2, slides 13–17 sobre Bayes e normalização. PPT 3, slides 6–23 e 31–36 sobre Markov, filtragem, previsão e localização. Smoothing e Viterbi não são pedidos.
- As restrições de visão, memória, generalização e a preferência pela segunda ordem foram transmitidas pelo grupo. Não atribuir ao PDF regras que ele não explicita.

## 2. O que o enunciado exige

- Usar a configuração TP2 de [pacman.py](pacman.py), mapa `maps/originalClassic-single-ghost.txt`, um fantasma, políticas originais, incluindo `random_walk` quando assustado. A configuração inicial de 50% e 10 experiências é só o ponto de partida.
- Completar em [agents.py](agents.py) o modelo de observação, o filtro bayesiano e a inicialização e decisão de `pacmanHMM`. Cada política adaptada recebe perceções do HMM atualizado uma vez por jogada.
- Avaliar cada agente nas cinco precisões da secção 7. O mínimo do professor é 10 jogos **por precisão e agente**. O grupo escolheu 100. Apresentar pontuação média, taxa de vitória, evolução qualitativa da crença e comportamento, limitações, causas e tentativas de melhoria.
- Entregar código e relatório de até 10 páginas em grupo de dois no InforEstudante até **15/12/2026**, sem atraso. Explicar HMM, perceções, regras, desenvolvimento e resultados. Citar fontes não originais e declarar todos os usos de IA, incluindo análise, planeamento, diagnóstico e eventual implementação. Saber defender as decisões.
- Extra facultativo, fora da grelha principal. Variar também a probabilidade de ouvir o fantasma nos cinco níveis, comparar com a versão original e justificar as alterações. Se a ausência de som for independente da posição, nesse passo basta prever sem incorporar uma leitura. Pode recuperar até 10% da nota.

## 3. Fronteira entre motor, HMM, perceções e política

| Componente | Informação e responsabilidade |
|---|---|
| Motor e sensor original | Mantêm o estado real, geram a leitura ruidosa e executam movimentos e colisões. Preservar as regras. |
| HMM | Usa internamente a lista de células válidas, adjacências, índices, modelo do sensor e histórico probabilístico necessário. O spawn fixo é conhecido. Nunca consulta a trajetória verdadeira. |
| Perceções | Podem converter índices e coordenadas internamente em sinais relativos, como fazem os sensores originais. A política não recebe coordenadas, dimensões, mapa ou matrizes globais. |
| Política reativa | Decide deterministicamente a partir dos sinais autorizados, orientação e até três bits de memória reativa. Usar prioridades fixas nos empates. |
| Avaliador | Pode ler a verdade de referência só para métricas. Nunca devolve essa informação à política ou ao filtro, nem altera o consumo de aleatoriedade da simulação. |

### Visão e movimento

- Só observar frente, trás, esquerda e direita em linha reta até à primeira parede. Pode contar e valorizar pastilhas e super pastilhas visíveis e medir a distância até à parede. Não ver através de obstáculos, depois de curvas ou em corredores laterais.
- Reconhecer uma interseção apenas ao estar nela, pelas saídas imediatas. Reconhecer um beco quando só é possível voltar atrás. Não sondar antecipadamente cruzamentos ou becos.
- Não consultar coordenadas próprias, dimensões, mapa global ou alimentos fora do campo visual para decidir. Sem BFS, A*, mapas de visitas, memória de comida ou histórico ilimitado de movimentos.
- Mesmas perceções e mesmo estado interno implicam a mesma ação. Não sortear ações nem amostrar uma posição da distribuição para decidir. Preservar a aleatoriedade original do ambiente.

### Audição e perigo

- Uma única chamada a `noisy_ghost_position_sensor` por decisão no trabalho principal. A audição abrange todo o mapa, mesmo atrás de paredes. Uma leitura errada pode ser qualquer outra célula válida.
- Fugir com base na crença, mesmo quando errada. Derivar perceções relativas da distribuição atual e, se justificado, da previsão. Distinguir estimativa auditiva global de perigo imediato num corredor. Não limitar toda a audição ao campo visual.
- Proibido consultar posição, direção, identidade, `alive`, `scared`, contador de susto ou `ghost_frightened()` para informar o agente. Não usar a política de perseguição do Blinky no HMM.
- Um contador exato de 0 a 100 exige sete bits. Até existir uma solução autorizada, tratar o fantasma como potencialmente perigoso. Não esconder memória estratégica no HMM.

## 4. Inferência e reaparecimento

1. Usar a distribuição inicial uniforme sobre as N células válidas. A primeira leitura ocorre antes do primeiro movimento do fantasma. Não partir de uma posição real conhecida.
2. Construir a matriz de observação E. Para estado s e leitura o, usar p se coincidem e (1−p)/(N−1) caso contrário. O erro exclui paredes e posição verdadeira. Cada linha deve somar 1.
3. Na primeira ordem, usar como referência a transição uniforme entre vizinhos legais. Na segunda ordem, manter uma distribuição sobre pares (anterior, atual) e propagar para (atual, seguinte). Excluir o regresso à posição anterior quando existem alternativas. Se só existir essa saída, permiti-la. Inicialmente a direção é desconhecida. Não confundir o par de posições mais prováveis com uma distribuição conjunta.
4. Filtering estima o presente. Prever a partir da crença anterior, multiplicar pela verosimilhança da leitura e normalizar. Na segunda ordem, marginalizar sobre a posição anterior. Prediction estima a próxima posição sem nova evidência. Não avançar duas vezes a mesma distribuição entre leituras.
5. Testar normalização, não negatividade, paredes, becos, primeira leitura, inversões, equivalência da previsão densa e esparsa, e recuperação dos dois filtros após consumo.

### Consumo do fantasma

No motor original, uma jogada acrescenta 0, 1 ou 5 pontos sem fantasma e 10, 11 ou 15 com fantasma. Assim, **Δscore ≥ 10 entre decisões consecutivas** identifica o consumo neste cenário. Inicializar a referência em zero a cada partida. Uma pontuação absoluta isolada não identifica o acontecimento.

O motor é sequencial. Há uma verificação de colisão após o movimento do Pac-Man e outra após o do fantasma. No primeiro caso, o fantasma pode mover-se depois de reaparecer e antes da leitura seguinte. No segundo pode ainda estar no spawn. Definir e testar a distribuição de reinicialização sobre spawn e sucessores admissíveis sem consultar o momento real da colisão. Não assumir uma ponderação sem a justificar.

Descartar belief, previsão e pares anteriores ao consumo. Conservar os parâmetros estáticos. Incorporar a nova leitura uma única vez. Não esperar por evidência total nula, pois uma leitura ruidosa pode continuar compatível com estados errados. Uma probabilidade permanente de teletransporte em T acrescentaria massa ao spawn mesmo sem consumo.

**Decisão confirmada pelo grupo com autorização do professor.** Guardar a pontuação anterior para calcular o incremento entre decisões não conta para o limite de memória reativa. Usar essa referência exclusivamente para detetar o consumo do fantasma (Δscore ≥ 10), atualizá-la a cada decisão e reiniciá-la a zero em cada partida. Os três bits ficam livres para a estratégia. Não é necessário usar aritmética modular.

## 5. Adaptação dos modelos

Preservar a lógica do TP1 sempre que compatível. Descrever por modelo perceções, ações, regras ordenadas, desempates, bits usados e alterações. O filtro deve poder trocar de ordem sem mudar a política.

| Modelo | Comportamento que se pretende preservar |
|---|---|
| 1 | Fuga baseada na crença |
| 2 | Fuga e procura de pastilhas |
| 3 | Procura de comida em saídas seguras durante perseguições |
| 4 | Valorização das pastilhas e preferência por super pastilhas em empate |
| 5 | Modelo 2 com escolha pelo valor em pontos |
| 6 | Deteção de perigo e fuga urgente sem antecipar interseções ou becos |
| 7 | Classificação de saídas por perigo estimado |
| 8 | Modelo 7 com memória limitada para contrariar ciclos |
| 9 | Modelo 6 com memória limitada para contrariar ciclos |

Discutir depois um novo agente que combine risco estimado, comida visível e alternância de viragens. Uma preferência alternada não garante eliminar todos os ciclos. O agente HMM base atual é uma referência experimental separada.

## 6. Diagnóstico da versão bcefa62

- Os 11 testes unitários passaram, mas não cobrem todos os problemas abaixo. O sensor, os mapas e o Blinky coincidem com o original. O motor tem alterações de instrumentação. Procurar compatibilidade com o original e discutir antes de o alterar. Não substituir ficheiros sem preservar o trabalho existente.
- [Perceções](pacman_perceptions.py) consultam `alive` e `scared`, limitam a massa direcional à parede e usam limiares de 0,5. Rever a perda de informação abaixo do limiar. O máximo entre belief e prediction é uma heurística, não uma probabilidade exata de colisão.
- Rever `distance_to_next_intersection_or_dead_end` e a variante `visits_since_pellet`. A primeira antecipa a topologia e a segunda guarda um histórico incompatível com o limite de memória.
- Reprodução com ordem 2, precisão de 90%, modelo 9 e semente 11. Após reaparecer, a posição real recebeu probabilidade zero dos passos 152 a 317 inclusive. São 166 passos. Transformar este caso num teste de regressão.
- Em simulações até 1 500 passos, observou-se repetição nos últimos 300 passos. Período 30 no agente base e modelos 3 e 4 com semente 10, período 70 no modelo 9 com semente 11, todos com ordem 2 e precisão de 90%.
- Rever a sincronização da visualização. A crença é calculada antes dos movimentos e desenhada depois. Comparar estimativa e verdade no mesmo instante.
- Os resultados anteriores do HMM e dos modelos TP1 (commit `bcefa62`) usam sementes 10–109 e limite de 1 000 passos. Nas cinco precisões oficiais, a base ganhou 13/500 na ordem 1 e 28/500 na ordem 2. Na ordem 2, os modelos 3 e 4 ganharam 196/500 cada, o 6 ganhou 189/500 e o 9 ganhou 185/500. São dados históricos, não resultados da versão corrigida.

## 7. Protocolo experimental final

Usar **as mesmas 100 sementes distintas, de 1 a 100 inclusive**, em cada combinação. Reinicializar o jogo, a memória, os geradores usados e o HMM em cada partida. O parâmetro `ghost_true_prob` e a opção `--sensor-accuracy` recebem a precisão.

| Precisão p | Falha 1−p | Valor a passar | Jogos por modelo e ordem |
|---:|---:|---:|---:|
| 10% | 90% | 0.10 | 100 |
| 25% | 75% | 0.25 | 100 |
| 50% | 50% | 0.50 | 100 |
| 75% | 25% | 0.75 | 100 |
| 90% | 10% | 0.90 | 100 |

Para um agente, repetir as mesmas 100 sementes em cada uma das cinco precisões dá 500 partidas por ordem. Está confirmado o teste dos nove modelos nas duas ordens, com 4 500 partidas por ordem e 9 000 no total. Um eventual modelo 10 só acrescentaria outras 500 partidas por ordem em que fosse avaliado. Confirmar inclusão do agente HMM base antes da campanha. Os níveis de 30% e 70% dos ensaios antigos são opcionais.

### Antes da campanha

- Validar os casos de regressão e repetir uma pequena seleção de sementes para confirmar determinismo. Verificar que a avaliação não altera decisões. Comparar com o motor original.
- Usar **3 000 passos por partida** em todas as condições, com `--max-steps 3000`. Se a partida continuar em aberto após o passo 3 000, registar uma interrupção. O limite histórico foi 1 000 e o avaliador atual usa 20 000 por omissão.
- Para a campanha completa, usar [campanha.py](testes/campanha.py). O script [demonstrar_fuga.py](testes/demonstrar_fuga.py) serve para ensaios pontuais e começa na semente 1.

## 8. Implementação revista

- A audição projeta o máximo global da distribuição no eixo dominante do deslocamento relativo. Num empate entre eixos sinaliza ambos. A distância é a de Manhattan. Uma célula vizinha com massa prevista de pelo menos 0,5 também gera alerta imediato. Uma distribuição uniforme não produz direção atual. Empates entre células usam a primeira posição na ordem do mapa. Um máximo pouco provável pode induzir uma fuga desnecessária.
- Modelos 1–5 usam o alerta até quatro casas. Os modelos 6–9 consideram também avisos distantes. Urgência até três casas. O modelo 6 e a sua variante 9 só avaliam a interseção atual.
- Modelos 8 e 9 usam dois bits de contagem e um para desvio pendente. Sem comida visível, contam viragens à direita ou passagens em frente numa interseção. Ao terceiro caso, tentam virar à esquerda numa interseção sem urgência, sem comida e sem alerta à esquerda. Se a ação base já escolheu a esquerda na interseção, satisfaz o desvio. A memória não garante eliminar todos os ciclos.
- O modelo de ordem 2 usa apenas pares legais, com acumulação por índice. O modelo de ordem 1 reutiliza a previsão anterior. A cache partilha topologia e parâmetros fixos, nunca crenças entre jogos. A leitura da pontuação é separada dos três bits.
- O motor existente não foi alterado nesta revisão. Para comparar a posição real com o belief do mesmo instante usar o avaliador, pois a interface desenha o mundo após os movimentos. O modo de campanha desativa só as operações gráficas nos processos dedicados.
- O novo lançamento usa o modelo 9 e ordem 2 por omissão. Com o motor original do ZIP, o modo interativo só recebe a pontuação e não tem o limite do motor instrumentado.

### Correspondência com o código inicial do professor

| Linha no PDF | Linha no ZIP | Implementação em `agents.py` |
|---|---|---|
| 176 | 194 | `calculate_observation_probability` devolve a verosimilhança de uma leitura. |
| 183 | 201 | `bayesian_filter` incorpora a observação e guarda a previsão para a próxima decisão. |
| 193–219 | 211–227 | `pacmanHMM` chama `update_pacman_hmm`, que inicia a crença uniforme e obtém T e E de `_layout`. |
| 222–225 | 230–233 | O auxiliar lê o sensor uma vez e chama o filtro da ordem selecionada. |
| 230–232 | 235–237 | `choose_escape_direction` usa a crença, a previsão e a comida em vez de sortear a ação. |

Para usar a função de entrada e a configuração das linhas 15–25 de `pacman.py` no ZIP, correr `python pacman.py --agent hmm --order 1 --sensor-accuracy 0.5 --games 10`. Com o motor do projeto aplica-se também o limite de 3 000 passos. As nove políticas avaliadas usam o mesmo auxiliar de inferência antes das regras de decisão. A política de referência do comando anterior não entra nos 9 000 jogos.

### Comandos na raiz do projeto

Nos agentes 1–9, `--metric manhattan` é o valor por omissão. Com `--metric euclidean`, só muda a distância ao máximo da crença na perceção auditiva. A política de referência `--agent hmm` não usa essa distância.

```powershell
python -B -m unittest discover -s testes -p "teste*.py"
python -B -m testes.teste_fuga_crencas
python -B pacman.py --agent tp1 --model 9 --order 2 --games 1 --sensor-accuracy 0.9 --seed-start 11
python -B pacman.py --agent tp1 --model 8 --order 2 --games 1 --sensor-accuracy 0.5 --metric euclidean
python -B -m testes.campanha testes/repeticao_tp2_9000.jsonl --workers 6
python -B -m testes.campanha testes/repeticao_euclidiana.jsonl --metric euclidean --workers 6
python -B -m testes.comparar_distancias
python -B -m testes.divergencia_distancias
python -B -m testes.resumir_campanha
python -B -m testes.observar_crenca
python -B -m testes.comparar_previsoes
```

A campanha recusa sobrescrever ficheiros. Para repetir, escolher um novo nome de saída. O resumo valida o ficheiro oficial, incluindo a assinatura do código, antes de escrever tabelas. A experiência de 9 000 partidas não inclui o desafio extra.
