"""Run reproducible Pac-Man games and optionally save per-game JSON lines."""

import os
import argparse
import json
import tempfile
import random
from collections import Counter
from contextlib import nullcontext
from functools import partial
from itertools import groupby, product
from pathlib import Path


def sensor_accuracy(value):
    accuracy = float(value)
    if not 0 <= accuracy <= 1:
        raise argparse.ArgumentTypeError('sensor accuracy must be between 0 and 1')
    return accuracy


def longest_without_pellet(trace):
    steps_without_pellet = (
        step['pellets_before'] == step['pellets_after'] for step in trace
    )
    return max((sum(1 for _ in steps) for stalled, steps in groupby(steps_without_pellet)
                if stalled), default=0)


def summarize_games(records):
    results = Counter(record['status'] for record in records)
    return {
        'games_started': len(records),
        'victories': results['victory'],
        'defeats': results['defeat'],
        'interruptions': results['interrupted'],
        'mean_score': sum(record['score'] for record in records) / len(records),
        'win_rate': results['victory'] / len(records),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--seeds', nargs='+', type=int,
                        help='Explicit random seeds; overrides --iterations and --seed-start')
    parser.add_argument('--iterations', type=int, default=100,
                        help='Number of seeds per condition when --seeds is omitted (default: 100)')
    parser.add_argument('--seed-start', type=int, default=10,
                        help='First seed when generating seeds from --iterations (default: 10)')
    parser.add_argument('--max-steps', type=int, default=20000)
    parser.add_argument('--order', type=int, choices=(1, 2), default=1)
    parser.add_argument('--sensor-accuracy', nargs='+', type=sensor_accuracy, default=(0.5,))
    parser.add_argument('--policy', nargs='+', choices=('baseline', 'visits', 'tp1'), default=('baseline',))
    parser.add_argument('--model', nargs='+', type=int, choices=range(1, 10),
                        help='TP1 model number(s), used with --policy tp1')
    parser.add_argument('--version', default='working-tree')
    parser.add_argument('--output', type=Path, help='New JSON Lines file for the official games')
    parser.add_argument('--visual', action='store_true')
    args = parser.parse_args()
    if args.max_steps < 0:
        parser.error('--max-steps must be non-negative')
    if args.iterations < 1:
        parser.error('--iterations must be at least 1')
    seeds = args.seeds if args.seeds is not None else range(args.seed_start, args.seed_start + args.iterations)
    if 'tp1' in args.policy and not args.model:
        parser.error('--policy tp1 requires --model with one or more numbers from 1 to 9')
    if 'tp1' not in args.policy and args.model:
        parser.error('--model can only be used with --policy tp1')

    if not args.visual:
        os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
    os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT', '1')
    import agents
    import game_engine

    game_engine.VISUALISE = args.visual
    map_file = 'maps/originalClassic-single-ghost.txt'
    by_condition = {}
    output_context = args.output.open('x', encoding='utf-8') if args.output else nullcontext()
    with output_context as output:
        for variant in args.policy:
            models = args.model if variant == 'tp1' else (None,)
            for model, accuracy, seed in product(models, args.sensor_accuracy, seeds):
                if variant == 'tp1':
                    policy = partial(agents.pacman_reactive_agent, model_number=model,
                                     order=args.order)
                else:
                    policy = partial(agents.pacmanHMM, order=args.order, visit_tiebreak=variant == 'visits')
                random.seed(seed)
                result = game_engine.main(
                    policy, [agents.blinky_agent], [agents.random_walk],
                    map_file=map_file, ghost_true_prob=accuracy, return_result=True,
                    max_steps=args.max_steps, record_escape_changes=True, record_trace=True,
                )
                changes = result.pop('escape_changes')
                trace = result.pop('trace')
                record = {
                    'version': args.version, 'policy': variant, 'model': model, 'map': map_file,
                    'seed': seed, 'order': args.order, 'sensor_accuracy': accuracy,
                    'sensor_error_rate': round(1.0 - accuracy, 10),
                    'max_steps': args.max_steps, **result,
                    'longest_without_pellet': longest_without_pellet(trace),
                    'first_escape_changed_from_pellet_choice': changes[0] if changes else None,
                    'escape_change_count': len(changes),
                }
                by_condition.setdefault((variant, model, accuracy), []).append(record)
                line = json.dumps(record, sort_keys=True)
                print(line)
                if output is not None:
                    output.write(line + '\n')
                    output.flush()

    for (variant, model, accuracy), records in by_condition.items():
        print(json.dumps({
            'summary': True, 'version': args.version, 'order': args.order,
            'policy': variant, 'model': model, 'sensor_accuracy': accuracy,
            **summarize_games(records),
        }, sort_keys=True))

    # Tiny deterministic map confirms that a completed game is reported as a
    # victory (the two official games usually end in defeat).
    if args.visual:
        return
    policy = partial(agents.pacmanHMM, order=args.order)
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as map_file:
        map_file.write('%%%%%\n%P.G%\n%%%%%\n')
        victory_map = map_file.name
    try:
        random.seed(0)
        result = game_engine.main(
            policy,
            [agents.stationary_agent],
            [agents.stationary_agent],
            map_file=victory_map,
            ghost_true_prob=0.5,
            return_result=True,
            max_steps=10,
        )
        print(json.dumps({'scenario': 'controlled_victory', **result}, sort_keys=True))
        result = game_engine.main(
            policy,
            [agents.stationary_agent],
            [agents.stationary_agent],
            map_file=victory_map,
            ghost_true_prob=0.5,
            return_result=True,
            max_steps=0,
        )
        print(json.dumps({'scenario': 'controlled_interruption', **result}, sort_keys=True))
    finally:
        os.unlink(victory_map)


if __name__ == '__main__':
    main()
