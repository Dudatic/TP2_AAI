from argparse import ArgumentParser
from functools import partial
import random
from inspect import signature

import game_engine
import agents
import numpy as np

if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--order", type=int, choices=(1, 2), default=2, help="HMM order")
    parser.add_argument("--agent", choices=("hmm", "tp1"), default="tp1",
                        help="Pac-Man policy: HMM escape agent or a TP1 model")
    parser.add_argument("--model", type=int, choices=range(1, 10), default=9,
                        help="TP1 Pac-Man model number (1-9), used with --agent tp1")
    parser.add_argument("--sensor-accuracy", type=float, default=0.5)
    parser.add_argument("--metric", choices=("manhattan", "euclidean"), default="manhattan",
                        help="Distance used by the nine TP1 policies")
    parser.add_argument("--seed-start", type=int, default=1)
    parser.add_argument("--games", type=int, default=10)
    parser.add_argument("--max-steps", type=int, default=3000)
    args = parser.parse_args()
    if args.agent == "hmm" and args.metric != "manhattan":
        parser.error("The baseline only uses adjacent cell risks. Select --agent tp1 for hearing.")
    if not 0 <= args.sensor_accuracy <= 1 or args.games < 1 or args.max_steps < 1:
        parser.error("Use an accuracy in [0,1] and positive game and step counts.")

    map_file = 'maps/originalClassic-single-ghost.txt'
    scores = []
    victories = interruptions = 0
    if args.agent == "tp1":
        pacman_policy = partial(agents.pacman_reactive_agent, model_number=args.model,
                                order=args.order, metric=args.metric)
    elif args.order == 1:
        # Original TP2 entry point, with the single game_state argument.
        pacman_policy = agents.pacmanHMM
    else:
        pacman_policy = partial(agents.pacmanHMM, order=args.order)
    # The unmodified teaching engine only returns a score.
    extended = 'return_result' in signature(game_engine.main).parameters
    options = dict(return_result=True, max_steps=args.max_steps) if extended else {}
    if not extended:
        print("Original engine: score only, without a step limit.")
    for seed in range(args.seed_start, args.seed_start + args.games):
        random.seed(seed)
        result = game_engine.main(
            pacman_policy,
            [agents.blinky_agent, agents.pinky_agent, agents.inky_agent, agents.clyde_agent],
            [agents.random_walk for _ in range(4)],
            map_file=map_file, ghost_true_prob=args.sensor_accuracy,
            **options,
        )
        if not extended:
            scores.append(result)
            continue
        if result['interruption_reason'] == 'window_closed':
            break
        scores.append(result['score'])
        victories += result['status'] == 'victory'
        interruptions += result['status'] == 'interrupted'
    if scores and not extended:
        print(f"Games: {len(scores)}, average score: {np.mean(scores):.2f}")
    elif scores:
        print(f"Games: {len(scores)}, average score: {np.mean(scores):.2f}, "
              f"wins: {victories/len(scores):.1%}, interruptions: {interruptions}")
