"""Run from the project root with python -m experiments.step01_acquisition."""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt

from noesis_asr.audio.quantization import quantize
from noesis_asr.audio.sampling import sample, tone


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rate", type=int, default=8000, choices=range(500, 48001), metavar="HZ")
    parser.add_argument("--bits", type=int, default=3, choices=range(2, 17), metavar="B")
    parser.add_argument("--save-only", action="store_true")
    args = parser.parse_args()

    # Simulate four milliseconds. The dense curve is only a visual reference.
    pairs = sample(tone, args.rate, round(0.004 * args.rate))
    times = [1000 * t for t, _ in pairs]
    values = [x for _, x in pairs]
    delta = 2 ** (1 - args.bits)
    reconstructed, errors = [], []
    print(" n    t (ms)      x[n]   code     x_hat     error")
    for n, x in enumerate(values):
        code, x_hat = quantize(x, args.bits)
        error = x_hat - x
        reconstructed.append(x_hat)
        errors.append(error)
        if n < 8:
            print(f"{n:2}  {times[n]:8.4f}  {x:8.5f}  {code:5}  {x_hat:8.5f}  {error:+8.5f}")

    ink, blue, red = "#152e49", "#007c83", "#bf4925"
    fig, axes = plt.subplots(3, 1, figsize=(10, 7), sharex=True, layout="constrained")
    fig.suptitle(f"500 Hz tone   /   {args.rate:,} samples per second   /   {args.bits} bits",
                 fontsize=17, weight="bold", color=ink)
    a, b, c = axes
    dense = sample(tone, 250000, 1001)
    a.plot([t * 1000 for t, _ in dense], [x for _, x in dense], color=ink, lw=1.5)
    a.scatter(times, values, color=blue, s=35, zorder=3)
    a.set_title("1   Sampling     •     Dots mark the instants we measure", loc="left")
    b.scatter(times, values, facecolors="none", edgecolors=blue, s=45)
    b.vlines(times, values, reconstructed, color=red)
    b.scatter(times, reconstructed, color=red, marker="s", s=23)
    b.set_title(f"2   Quantization     •     Squares show stored amplitudes, spaced by {delta:.5g}", loc="left")
    for ax in (a, b):
        ax.set_ylim(-1.08, 1.08)
        ax.set_ylabel("Amplitude")
    if args.bits <= 4:
        b.set_yticks([k * delta for k in range(-2**(args.bits-1), 2**(args.bits-1))])
    c.bar(times, errors, width=650 / args.rate, color=red)
    c.axhline(0, color=ink, lw=1)
    for bound in (-delta/2, delta/2):
        c.axhline(bound, linestyle="--", color=blue)
    c.set_title("3   Error     •     Stored minus measured, with half-step guides", loc="left")
    c.set_ylabel("Error")
    c.set_xlabel("Time (ms)")
    for ax in axes:
        ax.set_xlim(-0.06, 4)
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", alpha=0.2)
        ax.set_axisbelow(True)
    path = Path("outputs") / f"step01_{args.rate}Hz_{args.bits}bit.png"
    path.parent.mkdir(exist_ok=True)
    fig.savefig(path, dpi=150)
    print(path)
    if not args.save_only:
        plt.show()


if __name__ == "__main__":
    main()
