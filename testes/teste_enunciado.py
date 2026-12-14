"""Contracts of the starter code, independent of the campaign results."""
import unittest
from unittest.mock import patch

import numpy as np

import agents
import game_engine as engine
import pacman_perceptions as senses
from testes.campanha import ACCURACIES, MAP


class StarterContract(unittest.TestCase):
    def setUp(self):
        grid, size = engine.load_map_from_file(MAP)
        positions = [(x, y) for y, row in enumerate(grid)
                     for x, tile in enumerate(row) if tile != engine.WALL]
        start = next((x, y) for x, y in positions if grid[y][x] == engine.PACMAN)
        self.state = dict(grid=grid, grid_size=size, valid_positions=positions, score=0,
                          pacman=dict(x=start[0], y=start[1], direction='right',
                                      model=None, ghost_true_prob=0.5))

    def test_sensor_and_transition_matrices(self):
        positions = self.state['valid_positions']
        n = len(positions)
        for p in ACCURACIES:
            with self.subTest(p=p):
                model = agents._layout(tuple(positions), p, 2)
                for key in ('T', 'E'):
                    self.assertEqual(model[key].shape, (n, n))
                    self.assertTrue((model[key] >= 0).all())
                    np.testing.assert_allclose(model[key].sum(axis=1), 1)
                np.testing.assert_allclose(model['E'].diagonal(), p)
                np.testing.assert_allclose(model['E'][~np.eye(n, dtype=bool)], (1-p)/(n-1))
                self.assertEqual(agents.calculate_observation_probability(positions, 0, 0, p), p)
                for i, pos in enumerate(positions):
                    legal = engine.get_valid_directions(pos, self.state['grid'], self.state['grid_size'])
                    expected = {engine.compute_new_pos(pos, d) for d in legal} or {pos}
                    self.assertEqual({positions[j] for j in np.flatnonzero(model['T'][i])}, expected)
                for (prev, current), moves in model['pair_transitions'].items():
                    self.assertAlmostEqual(sum(moves.values()), 1)
                    if np.count_nonzero(model['T'][current]) > 1:
                        self.assertNotIn((current, prev), moves)

    def test_original_entry_point(self):
        state = self.state
        positions = state['valid_positions']
        n = len(positions)
        pacman = state['pacman']
        def reading(s, index, accuracy):
            self.assertIs(s, state)
            self.assertEqual((index, accuracy), (0, 0.5))
            np.testing.assert_allclose(pacman['model']['belief'], np.full(n, 1/n))
            return positions[7]

        with patch.object(senses, 'noisy_ghost_position_sensor', side_effect=reading) as sensor, \
                patch.object(agents, 'bayesian_filter', wraps=agents.bayesian_filter) as update, \
                patch.object(agents, 'random_walk', side_effect=AssertionError):
            agents.pacmanHMM(state)
            sensor.assert_called_once()
            update.assert_called_once()
            self.assertEqual(update.call_args.args[0], 7)
        model = pacman['model']
        self.assertEqual(model['belief'].shape, (n,))
        np.testing.assert_allclose(model['belief'], model['E'][:, 7])
        np.testing.assert_allclose(model['prediction'], model['belief'] @ model['T'])
        self.assertIn(pacman['direction'], senses.local_exits(state))


if __name__ == '__main__':
    unittest.main()
