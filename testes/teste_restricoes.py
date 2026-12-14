"""Regression tests for the score signal, local vision and isolated evaluation."""
import unittest
from unittest.mock import patch
import numpy as np

import agents
import pacman_perceptions as senses


def corridor():
    return dict(pacman=dict(x=1, y=0, direction='right', model=None, ghost_true_prob=.9),
                valid_positions=[(x, 0) for x in range(7)], score=0,
                ghosts=[dict(start_x=5, start_y=0)], grid=['       '], grid_size=(7, 1))


class Restrictions(unittest.TestCase):
    def test_capture_before_or_after_ghost_move(self):
        for order in (1, 2):
            for gain in (10, 11, 15):
                for observed in (4, 5, 6):
                    state = corridor()
                    with self.subTest(order=order, gain=gain, x=observed), patch.object(
                        senses, 'noisy_ghost_position_sensor',
                        side_effect=[(0, 0), (1, 0), (observed, 0), (5, 0)]
                    ) as sensor:
                        agents.update_pacman_hmm(state, order)
                        state['score'] = 5
                        agents.update_pacman_hmm(state, order)
                        state['score'] += gain
                        current = agents.update_pacman_hmm(state, order)
                        prior = np.array([0, 0, 0, 0, .25, .5, .25])
                        expected = prior * current['E'][:, observed]
                        np.testing.assert_allclose(current['belief'], expected / expected.sum())
                        self.assertIsNone(current.get('pair_belief'))
                        self.assertAlmostEqual(current['prediction'].sum(), 1)
                        agents.update_pacman_hmm(state, order)
                        self.assertEqual(sensor.call_count, 4)
                        if order == 2:
                            self.assertIsNotNone(current['pair_belief'])

    def test_no_reset_on_pellets_even_above_ten_total(self):
        state = corridor()
        with patch.object(senses, 'noisy_ghost_position_sensor', return_value=(2, 0)), \
                patch.object(agents, 'reset_after_capture') as reset:
            for score in (0, 5, 6, 11, 12, 12):
                state['score'] = score
                agents.update_pacman_hmm(state, 2)
            reset.assert_not_called()

    def test_sight_stops_at_wall_but_sound_does_not(self):
        state = corridor()
        state['grid'] = ['  .%o  ']
        state['valid_positions'].remove((3, 0))
        with patch.object(senses, 'noisy_ghost_position_sensor', return_value=(4, 0)):
            agents.update_pacman_hmm(state, 2)
        self.assertEqual(senses.score_pellets_relative(state, 'front'), (1, 0))
        self.assertEqual(senses.ghost_distance_relative(state, 'front'), 3)

    def test_all_policies_without_ghost_access_and_with_three_bits(self):
        for number in range(1, 10):
            state = corridor()
            del state['ghosts']
            with patch.object(senses, 'noisy_ghost_position_sensor', return_value=(4, 0)):
                for bits in range(8):
                    state['pacman']['memory_bits'] = bits
                    agents.pacman_reactive_agent(state, number, order=2)
                    self.assertIn(state['pacman']['memory_bits'], range(8))
                    self.assertIn(state['pacman']['direction'], senses.local_exits(state))

    def test_pending_turn_uses_only_three_bits_and_respects_urgent_danger(self):
        for number in (8, 9):
            state = corridor()
            state['grid'] = ['       ', '       ', '       ']
            state['grid_size'] = 7, 3
            state['pacman'].update(y=1, memory_bits=7)
            state['valid_positions'] = [(x,y) for y in range(3) for x in range(7)]
            distances = dict(front=5, left=None, right=None, behind=None)
            choose = '_model_7_choose_action' if number == 8 else '_model_6_choose_action'
            for urgent in (True, False):
                result = (('right', urgent, True, distances) if number == 8 else
                          ('right', distances, urgent, True))
                state['pacman']['direction'] = 'right'
                with patch.object(agents, choose, return_value=result):
                    agents.PACMAN_MODELS[number](state)
                self.assertEqual(state['pacman']['direction'], 'down' if urgent else 'up')
                self.assertEqual(state['pacman']['memory_bits'], 7 if urgent else 0)

    def test_first_order_matches_dense_filter(self):
        state = corridor()
        with patch.object(senses, 'noisy_ghost_position_sensor',
                          side_effect=[(x, 0) for x in (2, 5, 1, 3)]):
            prior = np.full(7, 1/7)
            for x in (2, 5, 1, 3):
                model = agents.update_pacman_hmm(state)
                posterior = prior * model['E'][:, x]
                posterior /= posterior.sum()
                prior = posterior @ model['T']
                np.testing.assert_allclose(model['belief'], posterior)
                np.testing.assert_allclose(model['prediction'], prior)

    def test_second_order_matches_enumeration(self):
        state = corridor()
        observations = (0, 1, 4, 5, 6, 3)
        with patch.object(senses, 'noisy_ghost_position_sensor',
                          side_effect=[(x, 0) for x in observations]):
            model = agents.update_pacman_hmm(state, 2)
            pairs = dict(model['pair_prediction'])
            for x in observations[1:]:
                weighted = {k: v * model['E'][k[1], x] for k, v in pairs.items()}
                posterior = {k: v / sum(weighted.values()) for k, v in weighted.items()}
                pairs = {}
                for (i, j), weight in posterior.items():
                    exits = [k for k in (j-1, j+1) if 0 <= k < 7 and k != i] or [i]
                    for k in exits:
                        pairs[j, k] = pairs.get((j, k), 0) + weight / len(exits)
                model = agents.update_pacman_hmm(state, 2)
                self.assertEqual(set(model['pair_prediction']), set(pairs))
                for k, v in pairs.items():
                    self.assertAlmostEqual(model['pair_prediction'][k], v)


if __name__ == '__main__':
    unittest.main()
