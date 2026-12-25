import unittest
from math import inf

import numpy as np

from noesis_asr.dsp.energy import frames, measure


class EnergyTests(unittest.TestCase):
    def test_cancellation(self):
        level = measure([.5, -.5, .5, -.5])
        self.assertEqual((level.energy, level.power, level.rms), (1, .25, .5))
        self.assertAlmostEqual(level.dbfs, -6.020599913)

    def test_silence_and_reference(self):
        self.assertEqual(measure([0, 0]).dbfs, -inf)
        self.assertEqual(measure([1, -1]).dbfs, 0)
        with self.assertRaises(ValueError):
            measure([])

    def test_frame_boundaries(self):
        data = [1, -1, 0, 0, .5]
        self.assertEqual(list(frames(data, 2)), [(0, measure([1,-1])), (2, measure([0,0]))])
        with self.assertRaises(ValueError):
            list(frames(data, 0))

    def test_sine_and_gain(self):
        tone = np.sin(2 * np.pi * 500 * np.arange(4410) / 44100)
        a, b = measure(tone), measure(.5 * tone)
        self.assertAlmostEqual(a.rms, 1 / np.sqrt(2))
        self.assertAlmostEqual(a.dbfs, -3.01029996)
        self.assertAlmostEqual(b.energy, a.energy / 4)
        self.assertAlmostEqual(b.dbfs - a.dbfs, -6.020599913)
