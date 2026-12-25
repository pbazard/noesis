"""Compare two 50 ms windows and follow signal level through a recording."""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt

from noesis_asr.audio.waveform import read_mono, window_indices
from noesis_asr.dsp.energy import frames, measure

INK, SEA, RUST = "#18334c", "#007779", "#b54320"


def panels(title):
    fig, axes = plt.subplots(3, 1, figsize=(10, 7.6), layout="constrained")
    fig.suptitle(title, weight="bold", color=INK, fontsize=17)
    for ax in axes:
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", alpha=.2)
        ax.set_axisbelow(True)
        ax.margins(x=0)
    return fig, axes


def detail(samples, rate, start):
    levels = measure(samples)
    time = [1000 * k / rate for k in range(len(samples))]
    squares = [float(x) ** 2 for x in samples]
    totals = [0.0]
    for square in squares:
        totals.append(totals[-1] + square)

    fig, (a, b, c) = panels(f"From waveform to energy   /   {start:g}–{start+.05:g} seconds")
    a.plot(time, samples, color=SEA)
    for sign in (-1, 1):
        a.axhline(sign * levels.rms, color=RUST, ls="--", lw=1.3)
    a.set_title(f"1    Signed samples     •     Dashed lines at ±RMS ({levels.rms:.6g})")
    a.set_ylabel("Amplitude")
    b.fill_between(time, squares, color=SEA, alpha=.25)
    b.plot(time, squares, color=SEA, lw=1.3)
    b.axhline(levels.power, color=RUST, ls="--")
    b.set_title(f"2    Square each sample     •     Dashed line at mean square ({levels.power:.6g})")
    b.set_ylabel("Amplitude²")
    c.plot(time + [1000 * len(samples) / rate], totals, color=SEA, lw=2)
    c.plot([0, 1000 * len(samples) / rate], [0, levels.energy], ls="--", color=RUST)
    c.set_title(f"3    Add the squares     •     Total energy {levels.energy:.6g} over {len(samples):,} samples")
    c.set_ylabel("Cumulative energy")
    c.set_xlabel("Time within the window (ms)")
    for ax in (a, b, c):
        ax.set_xlim(0, 50)
    return fig


def overview(x, rate, excerpts):
    length = len(excerpts[0][1])
    points = list(frames(x, length))
    times = [(i + length / 2) / rate for i, _ in points]
    fig, (a, b, c) = panels("The same recording on linear and logarithmic scales")
    for (start, samples), color in zip(excerpts, (RUST, SEA)):
        level = measure(samples)
        a.plot([k * 1000 / rate for k in range(length)], samples,
               color=color, label=f"{start:g} s   /   {level.dbfs:.2f} dBFS", lw=1.4)
    a.set(title="1    Two 50 ms excerpts on one amplitude scale", ylabel="Amplitude", xlabel="Time within window (ms)")
    a.legend(ncol=2, loc="upper right", fontsize=9, framealpha=.95)
    a.margins(y=.25)
    b.plot(times, [v.rms for _, v in points], color=INK, lw=1.2)
    b.set(title="2    RMS per 50 ms frame", ylabel="RMS", ylim=(0, None))
    c.plot(times, [max(-100, v.dbfs) for _, v in points], color=INK, lw=1.2)
    c.set(title="3    Same frames in dBFS     •     Display floor −100 dBFS",
          ylabel="RMS (dBFS)", xlabel="Recording time (seconds)", ylim=(-100, 0))
    for (start, samples), color in zip(excerpts, (RUST, SEA)):
        level = measure(samples)
        for ax, value in ((b, level.rms), (c, max(-100, level.dbfs))):
            ax.axvline(start + .025, color=color, ls=":", lw=1.4)
            ax.scatter(start + .025, value, color=color, s=60, zorder=4, clip_on=False)
    print(f"{len(points)} complete frames, {len(x) % length} unused trailing samples")
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--starts", nargs=2, type=float, default=[5, 21], metavar=("A", "B"))
    parser.add_argument("--save-only", action="store_true")
    args = parser.parse_args()
    path = Path("data/audio/voice-sample-96kbps.mp4")
    if not path.exists():
        parser.error(f"Missing local recording {path}")
    rate, x = read_mono(path)
    excerpts = []
    for start in args.starts:
        try:
            first, stop = window_indices(start, .05, rate, len(x))
        except ValueError as exc:
            parser.error(str(exc))
        samples = x[first:stop]
        excerpts.append((first / rate, samples))
        print(f"\nx[{first}:{stop}] at {first/rate:g} s")
        for value in samples[:4]:
            print(f"{float(value):+.9f} squared = {float(value)**2:.10g}")
        print("First four:", measure(samples[:4]))
        print("Full frame:", measure(samples))
    start, samples = excerpts[1]
    out = Path("outputs")
    out.mkdir(exist_ok=True)
    tag = "_".join(f"{t:g}" for t, _ in excerpts)
    detail(samples, rate, start).savefig(out / f"step03_detail_{start:g}.png", dpi=145)
    overview(x, rate, excerpts).savefig(out / f"step03_compare_{tag}.png", dpi=145)
    if not args.save_only:
        plt.show()


if __name__ == "__main__":
    main()
