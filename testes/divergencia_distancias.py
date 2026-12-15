"""Find the first different action on a seeded pair, without using ghost truth."""
import argparse
import contextlib
import io
import os
import random

from testes.campanha import headless, LIMIT, MAP, ACCURACIES


def trace(order, number, accuracy, seed, metric):
    import agents
    import game_engine as engine
    import pacman_perceptions as senses

    rows = []
    random.seed(seed)

    def decide(state):
        player = state['pacman']
        heading = player['direction']
        agents.pacman_reactive_agent(state, number, order, metric=metric)
        model = player['model']
        peak = int(model['belief'].argmax())
        rows.append(dict(position=(player['x'], player['y']), heading=heading,
                         mode=state['valid_positions'][peak], mass=float(model['belief'][peak]),
                         hearing=model['hearing'], action=player['direction'],
                         points={d:senses.score_pellets_in_direction(state,d)[0]
                                 for d in senses.local_exits(state)}))

    with contextlib.redirect_stdout(io.StringIO()):
        result = engine.main(decide, [agents.blinky_agent], [agents.random_walk],
                             map_file=MAP, ghost_true_prob=accuracy,
                             return_result=True, max_steps=LIMIT)
    return rows, (result['status'],result['score'],result['steps'])


def compare(order, number, accuracy, seed):
    m, rm = trace(order,number,accuracy,seed,'manhattan')
    e, re = trace(order,number,accuracy,seed,'euclidean')
    print(order, number, accuracy, seed, rm, re)
    for step, (a,b) in enumerate(zip(m,e)):
        if a['action'] != b['action']:
            print('Step',step,'M',a,'E',b)
            return
    print('No different action in the common prefix')


if __name__ == '__main__':
    os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy',
                      PYGAME_HIDE_SUPPORT_PROMPT='1')
    parser = argparse.ArgumentParser()
    parser.add_argument('--order',type=int,choices=(1,2),default=1)
    parser.add_argument('--model',type=int,choices=range(1,10),default=3)
    parser.add_argument('--accuracy',type=float,choices=ACCURACIES,default=.25)
    parser.add_argument('--seeds',type=int,nargs='+',default=[9,30])
    args = parser.parse_args()
    headless()
    for seed in args.seeds:
        compare(args.order,args.model,args.accuracy,seed)
