"""Run two reproducible headless games and report escape decisions."""

import os
os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT', '1')

import argparse
import json
import tempfile
import random
from functools import partial

import agents
import game_engine


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--seeds', nargs='+', type=int, default=(10, 11))
    parser.add_argument('--max-steps', type=int, default=20000)
    parser.add_argument('--order', type=int, choices=(1, 2), default=1)
    args = parser.parse_args()

    game_engine.VISUALISE = False
    map_file = 'maps/originalClassic-single-ghost.txt'
    policy = partial(agents.pacmanHMM, order=args.order)
    for seed in args.seeds:
        random.seed(seed)
        result = game_engine.main(
            policy,
            [agents.blinky_agent],
            [agents.random_walk],
            map_file=map_file,
            ghost_true_prob=0.5,
            return_result=True,
            max_steps=args.max_steps,
            record_escape_changes=True,
        )
        changes = result.pop('escape_changes')
        print(json.dumps({
            'seed': seed,
            'order': args.order,
            'sensor_accuracy': 0.5,
            **result,
            'first_escape_changed_from_pellet_choice': changes[0] if changes else None,
            'escape_change_count': len(changes),
        }, sort_keys=True))

    # Tiny deterministic map confirms that a completed game is reported as a
    # victory (the two official games usually end in defeat).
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
