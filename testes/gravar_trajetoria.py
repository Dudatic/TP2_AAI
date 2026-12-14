"""Collect one fixed sensor trajectory for replay by both HMM filters."""

import os
os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT', '1')

import argparse
import json
import random
from pathlib import Path

import agents
import game_engine
import pacman_perceptions


def collect(seed, sensor_accuracy, max_steps):
    random.seed(seed)
    game_engine.VISUALISE = False
    rows = []
    cell_order = []

    def pacman_random_walk(game_state):
        nonlocal cell_order
        if not cell_order:
            cell_order = [list(position) for position in game_state['valid_positions']]
        # Capture state and sensor reading together, before the ghost moves.
        ghost = game_state['ghosts'][0]
        real_position = (ghost['x'], ghost['y'])
        reading = pacman_perceptions.noisy_ghost_position_sensor(
            game_state, 0, sensor_accuracy
        )
        rows.append({
            'step': game_state['step'],
            'score_before': game_state['score'],
            'reading_index': game_state['valid_positions'].index(reading),
            'real_ghost_position': list(real_position),
        })
        agents.random_walk(game_state['pacman'], game_state)

    result = game_engine.main(
        pacman_random_walk,
        [agents.blinky_agent],
        [agents.random_walk],
        map_file='maps/originalClassic-single-ghost.txt',
        ghost_true_prob=sensor_accuracy,
        return_result=True,
        max_steps=max_steps,
    )
    return {
        'map': 'maps/originalClassic-single-ghost.txt',
        'pacman_policy': 'random_walk',
        'ghost_policy': 'blinky_agent',
        'seed': seed,
        'sensor_accuracy': sensor_accuracy,
        'valid_positions': cell_order,
        'steps': result['steps'],
        'status': result['status'],
        'score': result['score'],
        'observations': rows,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--seed', type=int, default=10)
    parser.add_argument('--sensor-accuracy', type=float, default=0.5)
    parser.add_argument('--max-steps', type=int, default=1000)
    parser.add_argument('--output', default=Path(__file__).with_name('trajectory_seed10.json'))
    args = parser.parse_args()
    if not 0.0 <= args.sensor_accuracy <= 1.0:
        parser.error('--sensor-accuracy tem de estar entre 0 e 1')

    trajectory = collect(args.seed, args.sensor_accuracy, args.max_steps)
    with open(args.output, 'w', encoding='utf-8') as output_file:
        json.dump(trajectory, output_file, indent=2)
        output_file.write('\n')
    print(json.dumps({
        'output': str(args.output),
        'seed': trajectory['seed'],
        'sensor_accuracy': trajectory['sensor_accuracy'],
        'valid_positions': len(trajectory['valid_positions']),
        'steps': trajectory['steps'],
        'observations_recorded': len(trajectory['observations']),
        'status': trajectory['status'],
        'score': trajectory['score'],
    }, sort_keys=True))


if __name__ == '__main__':
    main()
