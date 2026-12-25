"""Decode mono audio at its native rate and locate samples by time."""
from math import isfinite

import numpy as np


def read_mono(path):
    """Use PyAV only for the container and codec. Assume a continuous mono track."""
    import av

    with av.open(str(path)) as container:
        if not container.streams.audio:
            raise ValueError("This file has no audio track")
        stream = container.streams.audio[0]
        rate = stream.codec_context.sample_rate
        frames = []
        for frame in container.decode(audio=0):
            if len(frame.layout.channels) != 1 or frame.sample_rate != rate:
                raise ValueError("Choose a constant-rate mono recording")
            values = frame.to_ndarray().reshape(-1)
            if values.dtype.kind in "iu":
                scale = 2 ** (8 * values.dtype.itemsize - 1)
                offset = scale if values.dtype.kind == "u" else 0
                values = (values.astype(float) - offset) / scale
            frames.append(values)
        if not frames:
            raise ValueError("Empty audio track")
        samples = np.concatenate(frames)
        # AAC can include extra samples to fill the final codec frame.
        if stream.duration is not None:
            count = round(stream.duration * stream.time_base * rate)
            samples = samples[:count]
    return rate, samples


def window_indices(start_seconds, duration_seconds, rate, size):
    """Snap start and length to the nearest sample, then use an exclusive stop."""
    if not isfinite(start_seconds) or start_seconds < 0 or duration_seconds <= 0 or rate <= 0:
        raise ValueError("Use a nonnegative start and positive duration and rate")
    first = round(start_seconds * rate)
    count = round(duration_seconds * rate)
    if count < 1 or first + count > size:
        raise ValueError("Choose a window that fits inside the recording")
    return first, first + count
