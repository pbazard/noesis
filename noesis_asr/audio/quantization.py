"""Signed linear PCM with nearest-even rounding and saturation."""


def quantize(value, bits):
    """Return an integer PCM code and the amplitude it represents."""
    if bits < 2:
        raise ValueError("Use at least two bits")
    scale = 2 ** (bits - 1)
    nearest = round(value * scale)
    code = max(-scale, min(scale - 1, nearest))
    return code, code / scale
