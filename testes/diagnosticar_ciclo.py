"""Record and find a repeated no-score Pac-Man route (HMM order 2)."""

import os
os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT', '1')

import argparse
import json
import random
from functools import partial
from pathlib import Path

import agents
import game_engine


def find_repeated_cycle(trace, minimum_period=2, maximum_period=60):
    n = len(trace)
    for period in range(minimum_period, min(maximum_period, n // 2) + 1):
        for start in range(0, n - 2 * period + 1):
            first = trace[start:start + period]
            second = trace[start + period:start + 2 * period]
            first_states = [
                (tuple(row['pacman_position']), row['heading_before'], row['action'])
                for row in first
            ]
            second_states = [
                (tuple(row['pacman_position']), row['heading_before'], row['action'])
                for row in second
            ]
            if first_states != second_states:
                continue
            scores = [row['score_before'] for row in first + second]
            if len(set(scores)) != 1:
                continue
            crossings = [
                row for row in first
                if len(row['legal_exits']) >= 3
            ]
            return {
                'start_step': first[0]['step'],
                'period': period,
                'repetitions_found': 2,
                'score_without_progress': scores[0],
                'crossing_decisions_first_period': crossings,
                'period_positions': [row['pacman_position'] for row in first],
            }
    return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--seed', type=int, default=10)
    parser.add_argument('--sensor-accuracy', type=float, default=0.5)
    parser.add_argument('--max-steps', type=int, default=3000)
    parser.add_argument('--model', type=int, choices=range(1, 10), help='TP1 policy instead of baseline')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    suffix = f'_modelo{args.model}' if args.model else ''
    policy = (partial(agents.pacman_reactive_agent, model_number=args.model, order=2)
              if args.model else partial(agents.pacmanHMM, order=2))
    output = args.output or Path(__file__).with_name(f'cycle_order2_seed{args.seed}{suffix}.json')
    random.seed(args.seed)
    game_engine.VISUALISE = False
    result = game_engine.main(
        policy,
        [agents.blinky_agent],
        [agents.random_walk],
        map_file='maps/originalClassic-single-ghost.txt',
        ghost_true_prob=args.sensor_accuracy,
        return_result=True,
        max_steps=args.max_steps,
        record_trace=True,
    )
    report = {
        'seed': args.seed,
        'sensor_accuracy': args.sensor_accuracy,
        'order': 2,
        'policy': 'tp1' if args.model else 'baseline',
        'model': args.model,
        'steps': result['steps'],
        'score': result['score'],
        'status': result['status'],
        'trace': result['trace'],
        'cycle': find_repeated_cycle(result['trace']),
    }
    with output.open('w', encoding='utf-8') as output_file:
        json.dump(report, output_file, indent=2)
        output_file.write('\n')
    summary = {key: value for key, value in report.items() if key != 'trace'}
    print(json.dumps({'output': str(output), **summary}, sort_keys=True))


if __name__ == '__main__':
    main()
