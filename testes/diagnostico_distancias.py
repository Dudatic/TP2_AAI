"""Replay discordant deaths and a fixed seed sample of interruptions."""
import contextlib
import io
import json
import os
import random
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from testes.campanha import MAP, LIMIT, headless
from testes.comparar_distancias import load_pairs

OUTPUT = Path('testes/diagnostico_distancias.jsonl')


def terminal_cycle(path):
    # At least 300 moves and three full repetitions, with no pellets collected.
    for period in range(2, 101):
        if path[-300+period:] == path[-300:-period]:
            start = len(path)-300
            while start and path[start-1] == path[start-1+period]:
                start -= 1
            return period, start
    return None, None


def replay(row):
    import agents
    import game_engine as engine
    import pacman_perceptions as senses
    metric = row.get('metric','manhattan')
    other = 'manhattan' if metric == 'euclidean' else 'euclidean'
    path = []
    result = dict(metric=metric, **{k:row[k] for k in ('model','order','accuracy','seed','status')})
    first = None
    last_food = 0

    def decide(state):
        nonlocal first, last_food
        p = state['pacman']
        before = p.copy()
        pos = p['x'], p['y']
        agents.pacman_reactive_agent(state,row['model'],row['order'],metric=metric)
        step = state['step']
        food = state['pellets_eaten']
        if path and path[-1][2] != food:
            last_food = step
        path.append((pos,p['direction'],food))
        if row['status'] != 'defeat':
            return

        model = p['model']
        terminal = step+1 == row['steps']
        # Re-evaluate only the policy on a copy, with the exact same posterior.
        if first is None or terminal:
            before['model'] = model.copy()
            hypothetical = dict(state, pacman=before)
            senses.update_hearing(hypothetical,other)
            agents.PACMAN_MODELS[row['model']](hypothetical)
            if first is None and (before['direction'],before.get('memory_bits')) != (
                    p['direction'],p.get('memory_bits')):
                first = step
        if not terminal:
            return

        ghost = state['ghosts'][0]
        truth = ghost['x'],ghost['y']
        estimate = state['valid_positions'][int(model['belief'].argmax())]
        def collision(direction):
            target = engine.compute_new_pos(pos,direction)
            if target == truth:
                return 'pacman'
            copy = ghost.copy()
            agents.blinky_agent(copy,dict(state,pacman=dict(p,x=target[0],y=target[1])))
            after = engine.compute_new_pos(truth,copy['direction'])
            return 'ghost' if after == target else 'safe'

        cause = collision(p['direction'])
        if cause == 'safe' or ghost['scared'] or first is None:
            raise ValueError((result, cause, first))
        result.update(cause=cause, correct=truth==estimate, gap=step-first,
                      swap_safe=collision(before['direction'])=='safe',
                      changed=before['direction']!=p['direction'],
                      position=pos, truth=truth, estimate=estimate, action=p['direction'])

    random.seed(row['seed'])
    with contextlib.redirect_stdout(io.StringIO()):
        game = engine.main(decide,[agents.blinky_agent],[agents.random_walk],map_file=MAP,
                           ghost_true_prob=row['accuracy'],return_result=True,max_steps=LIMIT)
    if any(game[k]!=row[k] for k in ('status','steps','score')) or game['pellets_eaten']!=row['pellets']:
        raise ValueError(result)
    if row['status']=='interrupted':
        period,start = terminal_cycle(path)
        result.update(period=period,start=start,last_food=last_food)
    return result


if __name__ == '__main__':
    os.environ.update(SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy',
                      PYGAME_HIDE_SUPPORT_PROMPT='1',OPENBLAS_NUM_THREADS='1')
    cases = []
    for pair in load_pairs():
        m,e = pair['m'],pair['e']
        for row in (m,e):
            if row['status']=='defeat' and m['status']!=e['status']:
                cases.append(row)
            elif row['status']=='interrupted' and pair['seed']<=10:
                cases.append(row)
    with ProcessPoolExecutor(6,initializer=headless) as pool:
        rows = list(pool.map(replay,cases,chunksize=4))
    OUTPUT.write_text(''.join(json.dumps(r)+'\n' for r in rows),encoding='utf8')
    print(len(rows),'replays verified')
