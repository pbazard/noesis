"""Sample a known mathematical signal at evenly spaced instants."""
from math import pi, sin


def tone(t, frequency=500, amplitude=0.8):
    """Time is in seconds. Frequency is in cycles per second."""
    phase = 2 * pi * frequency * t
    return amplitude * sin(phase)


def sample(signal, rate, count):
    """Return pairs of (time in seconds, amplitude) starting at t = 0."""
    if rate <= 0 or count < 0:
        raise ValueError("Use a positive rate and a nonnegative sample count")
    pairs = []
    for n in range(count):
        t = n / rate
        pairs.append((t, signal(t)))
    return pairs
