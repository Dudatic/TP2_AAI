"""Only the distance from the global MAP to Pac-Man may change."""
import math
import unittest
from unittest.mock import patch

import numpy as np
import agents
import pacman_perceptions as senses


class Distances(unittest.TestCase):
    def hearing(self, offset, metric, prediction=0.0):
        pos = [(0, 0), (1, 0), offset]
        model = dict(indices={xy:i for i, xy in enumerate(pos)}, belief=[0, 0, 1],
                     prediction=[1-prediction, prediction, 0])
        state = dict(valid_positions=pos, pacman=dict(x=0, y=0, model=model))
        return senses.update_hearing(state, metric)

    def test_equal_axes_and_no_rounding(self):
        self.assertEqual(self.hearing((2,-2), 'manhattan'), {'right':4, 'up':4})
        expected = math.sqrt(8)
        self.assertEqual(self.hearing((2,-2), 'euclidean'), {'right':expected, 'up':expected})
        self.assertGreater(self.hearing((3,1), 'euclidean')['right'], 3)
        self.assertEqual(self.hearing((0,-4), 'euclidean'), {'up':4})

    def test_only_expected_threshold_crossings(self):
        for threshold, expected in [(3, {(2,2)}), (4, {(2,3),(3,2)})]:
            changes = set()
            for x in range(28):
                for y in range(27):
                    m = senses.hearing_distance(x,y,'manhattan')
                    e = senses.hearing_distance(x,y,'euclidean')
                    if (m <= threshold) != (e <= threshold):
                        changes.add((x,y))
            self.assertEqual(changes, expected)

    def test_prediction_override(self):
        for metric in ('manhattan','euclidean'):
            self.assertEqual(self.hearing((3,2), metric, .5), {'right':1})
            self.assertGreater(self.hearing((3,2), metric, .49)['right'], 3)

    def test_same_sensor_stream_same_filter(self):
        cells = [(x,y) for y in range(5) for x in range(5)]
        for order in (1,2):
            states = [dict(pacman=dict(x=0,y=0,model=None,ghost_true_prob=.75),
                           valid_positions=cells) for _ in range(2)]
            for observation in [(2,2),(3,2),(3,3),(4,3)]:
                with patch.object(senses,'noisy_ghost_position_sensor',return_value=observation):
                    m = agents.update_pacman_hmm(states[0],order)
                    e = agents.update_pacman_hmm(states[1],order,metric='euclidean')
                for k in ('T','E','belief','prediction'):
                    np.testing.assert_array_equal(m[k],e[k])
                if observation == (2,2):
                    self.assertEqual(m['hearing']['right'],4)
                    self.assertLess(e['hearing']['right'],3)


if __name__ == '__main__':
    unittest.main()
