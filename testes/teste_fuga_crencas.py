"""Testes da mesma escolha de fuga chamada no fim de agents.pacmanHMM."""

import game_engine
import agents
import pygame
from unittest.mock import patch


PACMAN_POS = (3, 3)


def make_state(open_cells, pellets=()):
    """Build a small deterministic board and index its non-wall cells."""
    grid = [[game_engine.WALL for _ in range(7)] for _ in range(7)]
    for cell in open_cells:
        x, y = cell
        grid[y][x] = game_engine.EMPTY
    for cell, tile in pellets:
        x, y = cell
        grid[y][x] = tile
    valid_positions = [
        (x, y) for y, row in enumerate(grid) for x, tile in enumerate(row)
        if tile != game_engine.WALL
    ]
    return {
        'grid': grid,
        'grid_size': (7, 7),
        'valid_positions': valid_positions,
        'pacman': {
            'x': PACMAN_POS[0], 'y': PACMAN_POS[1], 'direction': 'up',
            'exit_risks': {},
        },
    }


def corridor_state(pellets=()):
    # Only left/right are legal; x=1 and x=5 hold residual probability.
    cells = [(x, 3) for x in range(1, 6)]
    return make_state(cells, pellets)


def distribution(state, masses):
    vector = [0.0] * len(state['valid_positions'])
    indices = {cell: i for i, cell in enumerate(state['valid_positions'])}
    for cell, probability in masses.items():
        vector[indices[cell]] = probability
    return vector


def run_case(name, state, belief_masses, prediction_masses, expected_risks,
             expected_direction):
    belief = distribution(state, belief_masses)
    prediction = distribution(state, prediction_masses)
    direction = agents.choose_escape_direction(state, belief, prediction)
    actual_risks = state['pacman']['exit_risks']
    assert actual_risks == expected_risks, (
        f"{name}: riscos esperados {expected_risks}, obtidos {actual_risks}"
    )
    assert direction == expected_direction, (
        f"{name}: direção esperada {expected_direction}, obtida {direction}"
    )
    print(f"{name}: riscos={actual_risks}; direção={direction} — OK")


def run_cases():
    corridor = corridor_state()

    # 1. Atual belief põe risco alto à esquerda; direita fica abaixo de 0,5.
    run_case(
        "Risco alto à esquerda", corridor,
        {(2, 3): 0.8, (1, 3): 0.2}, {(1, 3): 1.0},
        {'left': 0.8, 'right': 0.0}, 'right',
    )
    # 2. Desloca a mesma massa, mantendo o mesmo mapa de pastilhas.
    run_case(
        "Risco alto à direita", corridor,
        {(4, 3): 0.8, (5, 3): 0.2}, {(5, 3): 1.0},
        {'left': 0.0, 'right': 0.8}, 'left',
    )
    # 3. Só prediction torna a saída esquerda perigosa.
    run_case(
        "Perigo só na previsão", corridor,
        {(1, 3): 1.0}, {(2, 3): 0.8, (1, 3): 0.2},
        {'left': 0.8, 'right': 0.0}, 'right',
    )
    # 4. Só belief torna a saída esquerda perigosa.
    run_case(
        "Perigo só na crença atual", corridor,
        {(2, 3): 0.8, (1, 3): 0.2}, {(1, 3): 1.0},
        {'left': 0.8, 'right': 0.0}, 'right',
    )

    # 5. Com ambas as saídas seguras, a direção muda com as pastilhas.
    junction = [(x, 3) for x in range(1, 6)] + [(3, 2)]
    left_food = make_state(junction, [((2, 3), game_engine.DOT)])
    right_food = make_state(junction, [((4, 3), game_engine.DOT)])
    for name, state, expected in (
        ("Pastilha à esquerda", left_food, 'left'),
        ("Pastilha à direita", right_food, 'right'),
    ):
        run_case(name, state, {(1, 3): 1.0}, {(5, 3): 1.0},
                 {'left': 0.0, 'right': 0.0, 'up': 0.0}, expected)

    # 6a. Uma parede bloqueia a esquerda; a função só pode devolver direita.
    one_exit = make_state([(3, 3), (4, 3), (5, 3)])
    run_case("Parede bloqueia esquerda", one_exit,
             {(4, 3): 0.8, (5, 3): 0.2}, {(5, 3): 1.0},
             {'right': 0.8}, 'right')

    # 6b. Beco com uma única saída, mesmo quando essa saída tem risco alto.
    dead_end = make_state([(2, 3), (3, 3)])
    run_case("Beco com uma saída", dead_end,
             {(2, 3): 0.8, (3, 3): 0.2}, {(3, 3): 1.0},
             {'left': 0.8}, 'left')

    # 7. As duas saídas são perigosas; escolhe a de risco mínimo.
    run_case(
        "Ambas perigosas", corridor,
        {(2, 3): 0.7, (1, 3): 0.3}, {(4, 3): 0.5, (5, 3): 0.5},
        {'left': 0.7, 'right': 0.5}, 'right',
    )

def test_visit_tiebreak():
    junction = [(x, 3) for x in range(1, 6)] + [(3, 2)]
    state = make_state(junction)
    pacman = state['pacman']
    belief = distribution(state, {(1, 3): 1.0})
    prediction = distribution(state, {(5, 3): 1.0})

    pacman['x'], pacman['y'] = 3, 2
    agents.choose_escape_direction(state, belief, prediction, visit_tiebreak=True)
    pacman['x'], pacman['y'] = PACMAN_POS
    assert agents.choose_escape_direction(state, belief, prediction) == 'up'
    assert agents.choose_escape_direction(state, belief, prediction, visit_tiebreak=True) == 'right'

    dangerous = distribution(state, {(4, 3): 1.0})
    assert agents.choose_escape_direction(state, belief, dangerous, visit_tiebreak=True) == 'left'

    state['pellets_eaten'] = 1
    assert agents.choose_escape_direction(state, belief, prediction, visit_tiebreak=True) == 'up'
    print("Desempate por visitas, proteção contra perigo e reinício após pastilha — OK")


def test_window_close():
    quit_event = pygame.event.Event(pygame.QUIT)
    grid = ['%%%%%', '%PG.%', '%%%%%']
    with patch.object(game_engine, 'load_map_from_file', return_value=(grid, (5, 3))), \
            patch.object(pygame.event, 'get', return_value=[quit_event]), \
            patch.object(agents, 'choose_escape_direction') as choose:
        result = game_engine.main(
            agents.pacmanHMM, [agents.stationary_agent], [agents.stationary_agent],
            return_result=True,
        )
    choose.assert_not_called()
    assert result['status'] == 'interrupted' and result['steps'] == 0, result
    assert result['interruption_reason'] == 'window_closed', result
    print("Fechar janela antes de colisão — OK")


if __name__ == '__main__':
    run_cases()
    test_visit_tiebreak()
    test_window_close()
