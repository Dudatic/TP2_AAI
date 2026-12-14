"""Análise externa das partidas sem vitória do modelo 8 de segunda ordem."""
import contextlib
import io
import json
import os
import random
from collections import deque
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from testes.campanha import MAP, LIMIT, headless
from testes.resumir_campanha import SOURCE, validate


def replay(row):
    import agents
    import game_engine as engine
    import pacman_perceptions as senses

    trail = deque(maxlen=300)
    junctions = []
    final = {}
    last_food = 0

    def decide(state):
        nonlocal last_food
        agents.pacman_reactive_agent(state, 8, 2)
        p = state['pacman']
        current = p['x'], p['y']
        trail.append((current, p['direction']))
        if row['status']=='interrupted' and state['step'] >= LIMIT-300:
            exits = senses.local_exits(state)
            if len(exits) >= 3:
                hearing = p['model']['hearing']
                junctions.append((
                    any(senses.score_pellets_in_direction(state, d)[0] for d in exits),
                    min(hearing.values(), default=999) <= 3,
                    bool(p.get('memory_bits', 0) & 4),
                ))
        if state['step'] and state['pellets_eaten'] > final.get('food', 0):
            last_food = state['step']
        final['food'] = state['pellets_eaten']
        if state['step'] + 1 != row['steps'] or row['status'] != 'defeat':
            return
        ghost = state['ghosts'][0]
        if ghost['scared']:
            raise ValueError('Unexpected terminal state')
        actual = ghost['x'], ghost['y']
        estimate = state['valid_positions'][int(p['model']['belief'].argmax())]
        # Counterfactual for this move only. No observation is fed back.
        outcomes = {}
        for direction in senses.local_exits(state):
            target = engine.compute_new_pos(current, direction)
            if target == actual:
                outcomes[direction] = 'pacman'
                continue
            other = ghost.copy()
            agents.blinky_agent(other, dict(state, pacman=dict(p, x=target[0], y=target[1])))
            after = engine.compute_new_pos(actual, other['direction'])
            outcomes[direction] = 'ghost' if after == target else 'safe'
        cause = outcomes[p['direction']]
        if cause == 'safe':
            raise ValueError('Terminal collision not reproduced')
        final.update(cause=cause, alternative='safe' in outcomes.values(),
                     correct=actual == estimate, estimate=estimate, actual=actual,
                     position=current, action=p['direction'], outcomes=outcomes)

    random.seed(row['seed'])
    with contextlib.redirect_stdout(io.StringIO()):
        result = engine.main(decide, [agents.blinky_agent], [agents.random_walk],
                             map_file=MAP, ghost_true_prob=row['accuracy'],
                             return_result=True, max_steps=LIMIT)
    if any(result[k] != row[k] for k in ('steps','score','status')) or result['pellets_eaten'] != row['pellets']:
        raise ValueError(f"Different replay at {row['accuracy']}, seed {row['seed']}")
    if row['status'] == 'interrupted':
        seq = list(trail)
        period = next((p for p in range(2, 101) if seq[p:] == seq[:-p]), None)
        final.update(period=period, tail=LIMIT-last_food, distinct=len({pos for pos, _ in seq}),
                     junctions=len(junctions), visible=sum(t[0] for t in junctions),
                     urgent=sum(t[1] for t in junctions), pending=sum(t[2] for t in junctions))
    return dict(accuracy=row['accuracy'], seed=row['seed'], status=row['status'], **final)


if __name__ == '__main__':
    os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy',
                      PYGAME_HIDE_SUPPORT_PROMPT='1', OPENBLAS_NUM_THREADS='1')
    data = [json.loads(line) for line in SOURCE.read_text(encoding='utf8').splitlines()]
    validate(data)
    cases = [r for r in data if r['order']==2 and r['model']==8 and r['status']!='victory']
    with ProcessPoolExecutor(5, initializer=headless) as pool:
        records = list(pool.map(replay, cases, chunksize=4))
    Path('testes/desfechos_m8_ordem2.jsonl').write_text(
        ''.join(json.dumps(r)+'\n' for r in records), encoding='utf8')
    print(len(records), 'partidas reproduzidas e verificadas')
