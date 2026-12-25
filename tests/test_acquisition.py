import unittest

import numpy as np

from noesis_asr.audio.sampling import sample, tone
from noesis_asr.audio.quantization import quantize


class AcquisitionTests(unittest.TestCase):
    def test_times_and_amplitudes(self):
        times, amplitudes = zip(*sample(tone, 8000, 32))
        expected = np.arange(32) / 8000
        np.testing.assert_allclose(times, expected)
        np.testing.assert_allclose(amplitudes, 0.8 * np.sin(1000 * np.pi * expected), atol=1e-14)

    def test_signed_limits_and_ties(self):
        self.assertEqual(quantize(1, 3), (3, .75))
        self.assertEqual(quantize(-1.1, 3), (-4, -1))
        self.assertEqual(quantize(.125, 3), (0, 0))
        self.assertEqual(quantize(.375, 3), (2, .5))

    def test_pcm_reference(self):
        x = np.linspace(-1, 1, 501)
        for bits in (2, 3, 8, 16):
            scale = 2 ** (bits - 1)
            expected = np.clip(np.rint(x * scale), -scale, scale - 1)
            actual = [quantize(float(v), bits) for v in x]
            np.testing.assert_array_equal(actual, np.column_stack((expected, expected / scale)))

    def test_alias(self):
        x = sample(tone, 800, 32)
        y = sample(lambda t: -tone(t, 300), 800, 32)
        np.testing.assert_allclose(x, y, atol=1e-13)
