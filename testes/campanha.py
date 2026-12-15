"""Run from the project root with python -m testes.campanha OUTPUT.jsonl."""
import argparse
import contextlib
import hashlib
import io
import json
import os
import random
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path
from time import perf_counter

MAP = 'maps/originalClassic-single-ghost.txt'
ACCURACIES = (0.10, 0.25, 0.50, 0.75, 0.90)
LIMIT = 3000


def version():
    inputs = ('agents.py', 'pacman_perceptions.py', 'game_engine.py', MAP, __file__)
    return hashlib.sha256(b''.join(Path(f).read_bytes().replace(b'\r\n', b'\n')
                                   for f in inputs)).hexdigest()[:16]


def headless():
    """Disable graphics only in isolated workers. Keep the actual engine loop."""
    from types import SimpleNamespace
    import game_engine as engine
    screen = SimpleNamespace(fill=lambda color: None)
    engine.VISUALISE = False
    engine.load_images = lambda size: {}
    engine.pygame = SimpleNamespace(
        display=SimpleNamespace(set_mode=lambda size: screen, set_caption=lambda name: None),
        time=SimpleNamespace(Clock=lambda: None),
        event=SimpleNamespace(get=lambda: ()), quit=lambda: None)


def run(case, *, metric='manhattan'):
    import agents
    import game_engine as engine
    order, number, accuracy, seed = case
    previous = None
    hits = predictions = captures = missed = correct_turns = 0
    mass = 0.
    longest = stalled = last_food = 0
    example = None
    threshold_changes = 0

    def assess(state):
        nonlocal previous, hits, predictions, captures, missed, mass, correct_turns
        nonlocal longest, stalled, last_food, example, threshold_changes
        p = state['pacman']
        old_score = p['model']['previous_score'] if p['model'] else 0
        agents.pacman_reactive_agent(state, number, order, metric=metric)
        # Evaluation only, after the decision and before either body moves.
        model = p['model']
        ghost = state['ghosts'][0]
        truth = model['indices'][ghost['x'], ghost['y']]
        belief = model['belief']
        peak = int(belief.argmax())
        hits += int(peak == truth)
        # Same estimated position, before the adjacent-prediction override.
        gx, gy = state['valid_positions'][peak]
        dx, dy = abs(gx-p['x']), abs(gy-p['y'])
        limit = 4 if number <= 5 else 3
        if dx + dy > limit and dx*dx + dy*dy <= limit*limit and belief[peak] > 1/len(belief):
            threshold_changes += 1
        mass += float(belief[truth])
        missed += int(belief[truth] == 0)
        if state['score'] - old_score >= 10:
            captures += 1
        elif previous is not None:
            predictions += 1
            correct_turns += int(previous == truth)
        previous = int(model['prediction'].argmax())
        if state['step']:
            stalled = stalled + 1 if last_food == state['pellets_eaten'] else 0
            longest = max(longest, stalled)
        last_food = state['pellets_eaten']
        if state['step'] == 30 and seed == 1:
            example = dict(step=30, peak=float(belief.max()), real_mass=float(belief[truth]),
                           hearing=model['hearing'], action=p['direction'])

    engine.VISUALISE = False
    random.seed(seed)
    with contextlib.redirect_stdout(io.StringIO()):
        result = engine.main(assess, [agents.blinky_agent], [agents.random_walk],
                             map_file=MAP, ghost_true_prob=accuracy,
                             return_result=True, max_steps=LIMIT)
    if result['interruption_reason'] not in (None, 'step_limit'):
        raise RuntimeError(result)
    if result['pellets_eaten'] == last_food:
        longest = max(longest, stalled + 1)
    return dict(order=order, model=number, accuracy=accuracy, seed=seed,
                metric=metric, threshold_changes=threshold_changes,
                status=result['status'], steps=result['steps'], score=result['score'],
                pellets=result['pellets_eaten'], longest=longest, hits=hits,
                prediction_hits=correct_turns, forecasts=predictions,
                mass=mass, zero_mass=missed, captures=captures, example=example)


def main():
    from functools import partial
    parser = argparse.ArgumentParser()
    parser.add_argument('output', type=Path)
    parser.add_argument('--seeds', type=int, default=100, choices=range(1,101))
    parser.add_argument('--workers', type=int, default=5)
    parser.add_argument('--metric', choices=('manhattan', 'euclidean'), default='manhattan')
    args = parser.parse_args()
    os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy',
                      PYGAME_HIDE_SUPPORT_PROMPT='1', OPENBLAS_NUM_THREADS='1')
    tag = version()
    cases = list(product((1,2), range(1,10), ACCURACIES, range(1,args.seeds+1)))
    start = perf_counter()
    with args.output.open('x', encoding='utf8') as out, ProcessPoolExecutor(args.workers, initializer=headless) as pool:
        simulate = partial(run, metric=args.metric)
        for i, record in enumerate(pool.map(simulate, cases, chunksize=4), 1):
            record.update(version=tag, map=MAP, limit=LIMIT)
            out.write(json.dumps(record, ensure_ascii=False) + '\n')
            if i % 500 == 0 or i == len(cases):
                out.flush()
                print(i, 'games', round(perf_counter()-start, 1), 'seconds', flush=True)


if __name__ == '__main__':
    main()
