"""Inspect a mono voice recording at three time scales."""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from noesis_asr.audio.quantization import quantize
from noesis_asr.audio.waveform import read_mono, window_indices


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("audio", nargs="?", type=Path,
                        default=Path("data/audio/voice-sample-96kbps.mp4"))
    parser.add_argument("--start", type=float, default=21.0, help="Start in seconds")
    parser.add_argument("--save-only", action="store_true")
    args = parser.parse_args()
    if not args.audio.is_file():
        parser.error("Supply a mono audio file or add the recording to data/audio/")
    try:
        rate, x = read_mono(args.audio)
        first, stop = window_indices(args.start, 0.050, rate, len(x))
    except ValueError as exc:
        parser.error(str(exc))
    duration = len(x) / rate
    excerpt = x[first:stop]
    print(f"{rate:,} Hz | {len(x):,} samples | {duration:.6f} seconds")
    print(f"x[{first}:{stop}] contains {len(excerpt)} samples")
    print(" index     seconds      amplitude   simulated PCM16")
    for k, value in enumerate(excerpt[:8]):
        n = first + k
        code, _ = quantize(float(value), 16)
        print(f"{n:7d}  {n/rate:12.9f}  {value:+.8f}  {code:6d}")

    ink, sea, coral = "#162e48", "#007779", "#bf4925"
    fig, (a, b, c) = plt.subplots(3, 1, figsize=(11, 8), layout="constrained")
    fig.suptitle(f"One voice at three time scales   /   {rate:,} samples per second",
                 color=ink, fontsize=18, weight="bold")
    # Keep both extremes in each display column so short peaks remain visible.
    width = max(1, len(x) // 1800)
    starts = np.arange(0, len(x), width)
    a.vlines(starts / rate, np.minimum.reduceat(x, starts), np.maximum.reduceat(x, starts),
             color=sea, lw=0.9)
    a.axvspan(first/rate, stop/rate, color=coral, zorder=3)
    a.set(xlim=(0, duration), xlabel="Time from recording start (seconds)")
    a.set_title(f"01   Full recording     /     Orange marks the 50 ms starting at {first/rate:.5f} s")
    b.plot(np.arange(len(excerpt)) * 1000 / rate, excerpt, color=sea, lw=1.3)
    # Hand-selected search ranges for this particular worked example only.
    if args.audio == Path("data/audio/voice-sample-96kbps.mp4") and rate == 44100 and first == 926100:
        peaks = []
        for center in (325, 675, 1025, 1375, 1725, 2075):
            k = max(range(center - 50, center + 50), key=lambda i: excerpt[i])
            peaks.append(k)
        period = (peaks[-1] - peaks[0]) / (5 * rate)
        print(f"Peak offsets {peaks} | mean period {period*1000:.3f} ms | {1/period:.2f} Hz")
        b.scatter(np.array(peaks) * 1000 / rate, excerpt[peaks], color=coral, zorder=3)
    b.axvspan(0, 16000 / rate, color=coral, alpha=.35)
    b.set(xlim=(0, 50), xlabel="Time from selection start (ms)")
    b.set_title(f"02   Speech waveform     /     {len(excerpt):,} samples in 50 ms")
    y = excerpt[:16]
    c.plot(range(len(y)), y, "o-", color=coral, lw=1.2, ms=6)
    c.set(xticks=range(len(y)), xlabel=f"Sample offset k from index {first:,}")
    c.set_title(f"03   First 16 samples     /     Each step takes {1e6/rate:.3f} µs")
    for ax in (a, b, c):
        ax.set_ylabel("Amplitude")
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", alpha=.22)
        ax.set_axisbelow(True)
        ax.title.set_color(ink)
    path = Path("outputs") / f"step02_sample_{first}.png"
    path.parent.mkdir(exist_ok=True)
    fig.savefig(path, dpi=140)
    print(path)
    if not args.save_only:
        plt.show()


if __name__ == "__main__":
    main()
