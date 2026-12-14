"""Reproduce the model 9 diagnostic, observing each decision before motion."""
import os
from pathlib import Path
import random

from testes.campanha import ACCURACIES, LIMIT, MAP, headless


def collect(accuracy, seed=11, number=9):
    import agents
    import game_engine as engine
    import pacman_perceptions as senses
    from unittest.mock import patch

    rows = []
    sensor = senses.noisy_ghost_position_sensor
    reading = None

    def observe(*args):
        nonlocal reading
        reading = sensor(*args)
        return reading

    def decide(state):
        p = state['pacman']
        old_score = p['model']['previous_score'] if p['model'] else 0
        agents.pacman_reactive_agent(state, number, 2)
        ghost = state['ghosts'][0]
        truth = ghost['x'], ghost['y']
        model = p['model']
        belief = model['belief']
        peak = int(belief.argmax())
        rows.append(dict(step=state['step'], score=state['score'],
                         capture=state['score'] - old_score >= 10,
                         pacman=(p['x'], p['y']), action=p['direction'],
                         real=truth, reading=reading, estimate=state['valid_positions'][peak],
                         confidence=float(belief[peak]), mass=float(belief[model['indices'][truth]])))
    random.seed(seed)
    with patch.object(senses, 'noisy_ghost_position_sensor', observe):
        result = engine.main(decide, [agents.blinky_agent], [agents.random_walk], map_file=MAP,
                             ghost_true_prob=accuracy, return_result=True, max_steps=LIMIT)
    return rows, result


def examples(accuracy, rows, result):
    actions = {'up':'cima', 'down':'baixo', 'left':'esquerda', 'right':'direita'}
    selected = {0, 1, 2, 10, 30, len(rows) - 1}
    wrong = next((r['step'] for r in rows[3:] if r['reading'] != r['real']), None)
    if wrong is not None:
        selected.update((wrong-1, wrong, wrong+1))
    for r in rows:
        if r['capture']:
            selected.update((r['step']-1, r['step'], r['step']+1))
    errors = [r for r in rows if r['reading'] != r['real']]
    recovered = sum(r['estimate'] == r['real'] for r in errors)
    state = {'victory':'vitória', 'defeat':'derrota', 'interrupted':'interrupção'}[result['status']]
    lines = ['', f'## Sensor com {accuracy:.0%} de precisão', '',
             f"{result['steps']} passos, {result['score']} pontos, {state}. "
             f"Das {len(errors)} leituras erradas, o máximo do filtro coincidiu com a posição real em {recovered}.",
             '', '| Passo | Leitura | Real | Estimativa | Massa no máximo | Massa real | Ação | Reaparecimento |',
             '|---:|---|---|---|---:|---:|---|---|']
    for r in rows:
        if r['step'] in selected:
            lines.append(f"| {r['step']} | {r['reading']} | {r['real']} | {r['estimate']} | "
                         f"{r['confidence']:.2%} | {r['mass']:.2%} | {actions[r['action']]} | "
                         f"{'sim' if r['capture'] else ''} |")
    return lines


if __name__ == '__main__':
    os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy', PYGAME_HIDE_SUPPORT_PROMPT='1')
    headless()
    lines = ['# Evolução da crença — modelo 9, ordem 2, semente 11', '',
             'O diagnóstico lê a observação original uma única vez e regista a decisão antes de mover '
             'as personagens. A posição real fica apenas no avaliador. As tabelas mostram o início, '
             'uma leitura errada quando existe, os reaparecimentos e a última decisão. Os passos começam em zero. '
             'As trajetórias podem divergir entre precisões. Os valores percentuais estão arredondados.']
    for p in ACCURACIES:
        trace, outcome = collect(p)
        lines.extend(examples(p, trace, outcome))
        print(p, outcome['status'], outcome['steps'], outcome['score'],
              sum(r['mass']==0 for r in trace), sum(r['capture'] for r in trace))
    lines += [
        '', '## Leitura dos exemplos', '',
        'Com 10% de precisão, a primeira estimativa segue a leitura errada (6, 23). No passo 4, '
        'mesmo uma leitura correta ainda deixa apenas 1,19% na célula real. No passo 30, '
        'a estimativa já recuperou a célula correta apesar de uma leitura errada. '
        'Com 90%, a leitura do passo 2 deixa duas hipóteses quase empatadas. No passo 49, '
        'o histórico permite manter o máximo na posição real apesar do ruído. '
        'Uma crença concentrada pode, portanto, resistir ao ruído ou atrasar uma correção.',
        '', 'O modelo 9 venceu com 75% e 90%, mas precisou de 2 355 e 651 passos, respetivamente. '
        'Com 10%, conseguiu 246 pontos e perdeu. Estes exemplos mostram por que é útil '
        'separar pontuação, conclusão e duração. Uma única semente não permite ordenar as precisões.',
        '', '## Caso adicional de captura — modelo 1, ordem 2, semente 8', '',
        'A trajetória anterior não contém capturas. Este caso adicional foi escolhido por conter '
        'um reaparecimento. A pontuação só aciona a reinicialização na decisão seguinte.'
    ]
    trace, outcome = collect(.10, seed=8, number=1)
    if not any(r['capture'] for r in trace):
        raise ValueError('Rever exemplo de captura')
    lines.extend(examples(.10, trace, outcome))
    lines += [
        '', 'Nos passos 117 e 212, a leitura ruidosa aponta para longe do reaparecimento. '
        'O filtro coloca 50% no spawn e 16,67% em cada um dos três vizinhos. Em ambos os casos '
        'a célula verdadeira é um desses vizinhos. A reinicialização manteve a posição real possível '
        'mesmo quando o máximo da distribuição não coincidiu com ela.'
    ]
    Path('relatorio/Evolucao_Crenca.md').write_text('\n'.join(lines)+'\n', encoding='utf8')
