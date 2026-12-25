import tempfile
import unittest
import wave
from pathlib import Path

import numpy as np

from noesis_asr.audio.waveform import read_mono, window_indices


class WaveformTests(unittest.TestCase):
    def test_voice_window(self):
        self.assertEqual(window_indices(21, .05, 44100, 1159830), (926100, 928305))

    def test_bounds(self):
        self.assertEqual(window_indices(.5, .5, 10, 10), (5, 10))
        for start in (-1, .6):
            with self.assertRaises(ValueError):
                window_indices(start, .5, 10, 10)

    def test_signed_pcm(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "example.wav"
            with wave.open(str(path), "wb") as track:
                track.setparams((1, 2, 8000, 0, "NONE", ""))
                track.writeframes(np.array([-32768, 0, 16384], dtype="<i2").tobytes())
            rate, x = read_mono(path)
            self.assertEqual(rate, 8000)
            np.testing.assert_array_equal(x, [-1, 0, .5])
