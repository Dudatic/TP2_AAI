import unittest
from unittest.mock import patch

import agents


class TestHMM(unittest.TestCase):
    def setUp(self):
        self.positions = [(0, 0), (1, 0), (2, 0)]

    def run_readings(self, order, readings, true_prob=1.0):
        state = {
            'grid': ['   '],
            'grid_size': (3, 1),
            'valid_positions': self.positions,
            'pacman': {
                'x': 0, 'y': 0, 'direction': None,
                'ghost_true_prob': true_prob, 'model': None,
            },
        }
        coordinates = [self.positions[reading] for reading in readings]
        with patch.object(agents.pacman_perceptions, 'noisy_ghost_position_sensor',
                          side_effect=coordinates) as sensor:
            for _ in readings:
                agents.pacmanHMM(state, order=order)
                model = state['pacman']['model']
                for key in ('belief', 'prediction'):
                    self.assertEqual(len(model[key]), len(self.positions))
                    self.assertAlmostEqual(sum(model[key]), 1.0)
                    self.assertTrue(all(probability >= 0.0 for probability in model[key]))
                if model.get('pair_belief') is not None:
                    self.assertAlmostEqual(sum(model['pair_belief'].values()), 1.0)
                    self.assertTrue(all(p >= 0.0 for p in model['pair_belief'].values()))
            self.assertEqual(sensor.call_count, len(readings))
        return state['pacman']['model']

    def test_primeira_ordem_preve_antes_de_novo_movimento(self):
        model = self.run_readings(1, [1])
        self.assertEqual(list(model['belief']), [0.0, 1.0, 0.0])
        self.assertEqual(list(model['prediction']), [0.5, 0.0, 0.5])

    def test_segunda_ordem_distingue_os_dois_sentidos_do_corredor(self):
        for readings, pair, expected in (
            ([0, 1], (0, 1), [0.0, 0.0, 1.0]),
            ([2, 1], (2, 1), [1.0, 0.0, 0.0]),
        ):
            with self.subTest(readings=readings):
                model = self.run_readings(2, readings)
                self.assertEqual(model['pair_belief'], {pair: 1.0})
                self.assertEqual(list(model['belief']), [0.0, 1.0, 0.0])
                self.assertEqual(list(model['prediction']), expected)

    def test_segunda_ordem_permite_regressar_de_um_beco(self):
        model = self.run_readings(2, [1, 0])
        self.assertEqual(model['pair_belief'], {(1, 0): 1.0})
        self.assertEqual(list(model['prediction']), [0.0, 1.0, 0.0])

    def test_segunda_ordem_arranca_sem_direcao(self):
        model = self.run_readings(2, [0], true_prob=0.5)
        self.assertIsNone(model['pair_belief'])
        self.assertEqual(list(model['belief']), [0.5, 0.25, 0.25])
        self.assertEqual(list(model['prediction']), [0.125, 0.75, 0.125])
        self.assertEqual(model['pair_prediction'], {
            (0, 1): 0.5, (1, 0): 0.125, (1, 2): 0.125, (2, 1): 0.25,
        })

    def test_distribuicoes_permanecem_normalizadas_com_sensor_ruidoso(self):
        for order in (1, 2):
            with self.subTest(order=order):
                self.run_readings(order, [0, 1, 2, 1, 0, 1, 1, 2], true_prob=0.5)

    def test_segunda_ordem_recupera_de_leitura_impossivel(self):
        model = self.run_readings(2, [0, 2])
        self.assertIsNone(model['pair_belief'])
        self.assertEqual(list(model['belief']), [0.0, 0.0, 1.0])
        self.assertEqual(model['pair_prediction'], {(2, 1): 1.0})


if __name__ == '__main__':
    unittest.main()
