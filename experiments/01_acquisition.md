# 01 · From sound to integers

**Goal** — Predict the second dot on the graph and the number stored for it.

A microphone turns pressure changes into a varying voltage. A recording device filters
out high frequencies before sampling, then an analog-to-digital converter measures
the signal at regular times and assigns a code to each measurement.
We'll simulate those two operations with a tone whose exact value we know.
No microphone or pretrained model is involved.

Run from the Noesis folder. Close the plot window to return to the terminal.

```sh
.venv/bin/python -m experiments.step01_acquisition
```

The first eight measurements appear in the terminal. The figure is saved in
`outputs/` as well. In VS Code, use the Markdown preview (⌘⇧V) for the equations.

## 1 · Sampling chooses times

Read [sampling.py](../noesis_asr/audio/sampling.py). The tone has amplitude 0.8
relative to full scale and frequency 500 cycles per second. Each cycle spans
$2\pi$ radians, so the amplitude at time $t$ seconds is

$$x(t)=0.8\sin(2\pi\cdot500t).$$

One cycle takes $1/500=0.002$ seconds. At $f_s=8000$ samples per second,
the interval is $1/f_s=0.125$ milliseconds. That's 16 samples per cycle.
The first plot shows two cycles. The line uses a dense grid to illustrate
the known input. The dots are the only measurements retained.

$$t_n=n/f_s,\qquad x[n]=0.8\sin(2\pi\cdot500n/f_s).$$

For the second dot, $n=1$. The phase is $\pi/8$, so $x[1]\approx0.30615$.
Try predicting the peak's index before looking at the table.

## 2 · Quantization chooses amplitudes

Read [quantization.py](../noesis_asr/audio/quantization.py).
With $B$ bits there are $2^B$ possible codes. Signed 3-bit PCM uses
$-4,-3,-2,-1,0,1,2,3$. Divide each by 4 to get the stored amplitudes
from −1 to +0.75. The spacing is $\Delta=1/4$.

$$S=2^{B-1},\quad q=\operatorname{clip}(\operatorname{round}(Sx),-S,S-1),
\quad \hat{x}=q/S.$$

For the second dot, $4\times0.30615=1.2246$. Rounding gives code 1.
The square sits at $1/4=0.25$. Exact halfway cases round to the even integer.

## 3 · Measure the loss

The bottom panel plots $e[n]=\hat{x}[n]-x[n]$. For the second dot,
$e[1]\approx-0.05615$. A negative bar means the stored value is lower.
Nearest rounding gives $|e|\leq\Delta/2$ when the nearest code is available.
Clipping to a limit can break that bound.

## 4 · Change one thing at a time

Before running, predict which panel changes. Compare the PNGs in outputs.
Check the vertical scale on the error plot because it adjusts automatically.

```sh
.venv/bin/python -m experiments.step01_acquisition --bits 8
.venv/bin/python -m experiments.step01_acquisition --bits 2
.venv/bin/python -m experiments.step01_acquisition --rate 800
```

- **8 bits** — Which dots move? The times stay fixed. The amplitude spacing
  shrinks from 1/4 to 1/128. Set a breakpoint on the line computing error
  and step through the first two iterations with F10.
- **2 bits** — Why does the positive peak cross a dashed line?
  The largest code represents 0.5. At the peak, the error is −0.3.
- **800 Hz sampling** — This intentionally skips anti-alias filtering.
  The sampling rate is below twice the tone frequency. At integer sample indices,
  $\sin(2\pi 500n/800)=\sin(-2\pi 300n/800)$.
  A 300 Hz tone with inverted sign gives exactly the same samples.
  This ambiguity is aliasing. More bits cannot remove it.

**Checkpoint** — At 16 kHz and 16 bits, how many samples represent 4 ms,
and what code represents the peak of 0.8? Verify by changing the launch arguments
in [launch.json](../.vscode/launch.json) and inspecting the variables in the debugger.

<details><summary>Check your calculation</summary>

64 samples. The first peak occurs at index 8. Its code is round(32768 × 0.8) = 26214.

</details>
