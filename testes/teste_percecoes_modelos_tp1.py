"""Deterministic checks for TP1 perceptions backed by HMM beliefs."""

import unittest
from unittest.mock import patch

import agents
import game_engine
import pacman_perceptions as perceptions


def make_corridor(pacman=(3, 3), scared=False):
    grid = [[game_engine.WALL for _ in range(7)] for _ in range(7)]
    for x in range(1, 6):
        grid[3][x] = game_engine.EMPTY
    positions = [
        (x, y) for y, row in enumerate(grid)
        for x, tile in enumerate(row) if tile != game_engine.WALL
    ]
    model = {'belief': [0.0] * len(positions), 'prediction': [0.0] * len(positions)}
    return {
        'grid': grid, 'grid_size': (7, 7), 'valid_positions': positions,
        'ghosts': [{'alive': True, 'scared': scared, 'x': 5, 'y': 3}],
        'pacman': {'x': pacman[0], 'y': pacman[1], 'direction': 'up', 'model': model,
                   'exit_risks': {}},
    }


def put_mass(state, vector, position, mass):
    index = state['valid_positions'].index(position)
    state['pacman']['model'][vector][index] = mass


class TP1BeliefPerceptionTests(unittest.TestCase):
    def test_current_and_predicted_risk_on_both_exits(self):
        state = make_corridor()
        put_mass(state, 'belief', (2, 3), 0.6)
        risks = perceptions.risk_by_legal_exit(
            state, state['pacman']['model']['belief'], state['pacman']['model']['prediction']
        )
        self.assertEqual(risks, {'left': 0.6, 'right': 0.0})
        self.assertIs(perceptions.ghost_left(state, range=2), True)
        self.assertIs(perceptions.ghost_right(state, range=2), False)

        state = make_corridor()
        put_mass(state, 'prediction', (4, 3), 0.7)
        risks = perceptions.risk_by_legal_exit(
            state, state['pacman']['model']['belief'], state['pacman']['model']['prediction']
        )
        self.assertEqual(risks, {'left': 0.0, 'right': 0.7})
        self.assertIs(perceptions.ghost_left(state, range=2), False)
        self.assertIs(perceptions.ghost_right(state, range=2), True)

    def test_directional_range_wall_and_distance_values(self):
        state = make_corridor(pacman=(4, 3))
        put_mass(state, 'belief', (1, 3), 0.8)
        self.assertIs(perceptions.ghost_left(state, range=2), False)
        self.assertIs(perceptions.ghost_left(state, range=3), True)
        self.assertEqual(perceptions.ghost_distance_in_direction(state, 'left'), 3)

        state['grid'][3][2] = game_engine.WALL
        self.assertIs(perceptions.ghost_left(state, range=3), False)
        self.assertIsNone(perceptions.ghost_distance_in_direction(state, 'left'))

        state = make_corridor()
        put_mass(state, 'prediction', (2, 3), 0.5)
        self.assertEqual(perceptions.ghost_distance_in_direction(state, 'left'), 1)

    def test_relative_directions_and_scared_ghost(self):
        state = make_corridor()
        expected = ('up', 'right', 'down', 'left')
        for heading, result in zip(('up', 'right', 'down', 'left'), (
                expected, ('right', 'down', 'left', 'up'),
                ('down', 'left', 'up', 'right'), ('left', 'up', 'right', 'down'))):
            state['pacman']['direction'] = heading
            self.assertEqual(tuple(
                perceptions.relative_to_absolute_direction(state, relative)
                for relative in ('front', 'right', 'behind', 'left')
            ), result)

        state = make_corridor(scared=True)
        put_mass(state, 'belief', (2, 3), 1.0)
        self.assertIs(perceptions.ghost_frightened(state), True)
        self.assertIs(perceptions.ghost_left(state, range=2), False)
        self.assertIsNone(perceptions.ghost_distance_in_direction(state, 'left'))

    def test_unique_legal_exit_is_selected(self):
        state = make_corridor()
        state['grid'][3][2] = game_engine.WALL
        belief = [0.0] * len(state['valid_positions'])
        prediction = [0.0] * len(state['valid_positions'])
        put_mass(state, 'belief', (4, 3), 1.0)
        belief = state['pacman']['model']['belief']
        self.assertEqual(agents.choose_escape_direction(state, belief, prediction), 'right')

    def test_model_9_memory_changes_the_action(self):
        state = make_corridor()
        # Add an upward legal branch to make this a junction.
        state['grid'][2][3] = game_engine.EMPTY
        state['valid_positions'] = [
            (x, y) for y, row in enumerate(state['grid'])
            for x, tile in enumerate(row) if tile != game_engine.WALL
        ]
        pacman = state['pacman']
        chosen = []
        with patch.object(agents, '_model_9_food_visible', return_value=False), \
             patch.object(agents, '_model_6_choose_action', return_value=('right', False, True, False)), \
             patch.object(agents, 'set_pacman_relative_direction',
                          side_effect=lambda _state, direction: chosen.append(direction)):
            pacman['memory_bits'] = 2
            agents.pacman_model_9(state)
            self.assertEqual(chosen[-1], 'right')
            self.assertEqual(pacman['memory_bits'], agents.MODEL_9_PENDING_LEFT | 3)
            agents.pacman_model_9(state)
            self.assertEqual(chosen[-1], 'left')
            self.assertEqual(pacman['memory_bits'], 0)


if __name__ == '__main__':
    unittest.main(verbosity=2)
