"""Discrete signal levels in normalized digital units."""
from dataclasses import dataclass
from math import inf, log10, sqrt


@dataclass(frozen=True)
class Levels:
    energy: float
    power: float
    rms: float
    dbfs: float


def measure(samples):
    """Use a full-scale peak of 1 as the reference for RMS dBFS."""
    energy = 0.0
    count = 0
    for sample in samples:
        x = float(sample)
        energy += x * x
        count += 1
    if count == 0:
        raise ValueError("A frame must contain at least one sample")
    power = energy / count
    rms = sqrt(power)
    dbfs = 20 * log10(rms / 1.0) if rms > 0 else -inf
    return Levels(energy, power, rms, dbfs)


def frames(samples, length):
    """Yield the start index and levels for each complete, nonoverlapping frame."""
    if length <= 0:
        raise ValueError("Frame length must be positive")
    for start in range(0, len(samples) - length + 1, length):
        yield start, measure(samples[start:start + length])
