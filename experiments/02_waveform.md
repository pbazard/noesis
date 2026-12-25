# 02 · Where is one sample of your voice?

Open the Markdown preview with ⌘⇧V. Select **Phase I • 02 Your voice waveform**
in Run and Debug and press F5. Or run this from the Noesis folder.

```sh
.venv/bin/python -m experiments.step02_waveform
```

![Three views of your voice](../outputs/step02_sample_926100.png)

Read from top to bottom. Orange selects 50 ms, then the first 16 measurements.
The top panel keeps the minimum and maximum of each group of adjacent samples
so narrow peaks survive the reduction to screen width. In the last panel the
dots are data. The connecting line guides your eye. Each panel has its own vertical scale.

## 1 · From a formula to a measurement

Recall the sine wave from [Step 01](01_acquisition.md).

$$x(t)=A\sin(2\pi ft).$$

| Symbol | Meaning | Units |
|---|---|---|
| $t$ | When you observe the signal | seconds |
| $f$ | How often the wave repeats | cycles per second (Hz) |
| $A$ | Largest absolute height of this sine wave | amplitude units |
| $ft$ | How many cycles have elapsed since zero | cycles |
| $2\pi ft$ | Angle reached, since one revolution spans $2\pi$ radians | radians |
| $x(t)$ | Signed height at that moment | amplitude units |

For example, after a quarter of a period, $t=1/(4f)$. Substituting gives
$ft=1/4$, so the angle is $\pi/2$ and the height is $A$.

Your voice changes shape as you speak. We can still ask for its height at a
particular instant, even without a single formula for the whole recording.
In code we look up that value in an array.

## 2 · Two clocks

The wave has a period $T=1/f$ wherever it approximately repeats.
The recorder has a **sampling interval** $T_s=1/f_s$ everywhere on its uniform grid.
The subscript $s$ stands for sampling. Your file has $f_s=44{,}100$ samples per second.

$$T_s=\frac{1\ \text{second}}{44{,}100\ \text{samples}}
\approx 0.000022676\ \text{seconds per sample}
=22.676\ \mu\text{s per sample}.$$

A microsecond is one millionth of a second. If you advance $n$ sample intervals
from time zero, the elapsed time is $nT_s$. The first sample has index zero.

$$t_n=nT_s=\frac{n}{f_s},\qquad x[n]=x(t_n).$$

The second equality describes ideal sampling. In our file, $x[n]$ is the decoded
approximation. For a sine, substitution would give $x[n]=A\sin(2\pi fn/f_s)$.
The ratio $f/f_s$ is cycles per sample. Its reciprocal tells us how many samples
span a cycle. The sampling grid keeps ticking even during silence.

## 3 · Follow the bytes into Python

[read_mono](../noesis_asr/audio/waveform.py) uses PyAV for MP4 unpacking and AAC
decoding, then joins the decoded blocks in order. Mono means one value per instant.
The file name's 96 kbps refers to a compressed data rate. It does not specify
the sample rate or original microphone bit depth. AAC is lossy. The decoded
floating-point values cannot tell us the exact original converter codes.

The track length is 26.3 seconds. Multiplying seconds by samples per second
cancels the time units and leaves a count.

$$N=26.3\times44{,}100=1{,}159{,}830.$$

The decoder here produced 1,133 blocks of 1,024 samples each. That's
1,160,192 values. We trim 362 extra values at the end to match the track duration.
Index $N-1$ is the last sample, so its timestamp is one interval before 26.3 s.

## 4 · Zoom to 21 seconds

Solve $t_n=n/f_s$ for $n$ by multiplying both sides by $f_s$.
For times between grid points we round to the nearest index.

$$n_0=21\times44{,}100=926{,}100.$$

Here $n_0$ is the first index of our selection. Its length $L$ comes from
converting milliseconds to seconds before multiplying.

$$L=\frac{50}{1000}\times44{,}100=2{,}205.$$

```python
excerpt = x[926100:928305]
```

Python excludes the stop index. Subtract the endpoints to check the length.
Let $k$ count steps from the start of this selection. Then
$y[k]=x[n_0+k]$. The local time is $k/f_s$ and the recording time is $(n_0+k)/f_s$.

| Local $k$ | Recording index | Time (s) | Decoded amplitude |
|---:|---:|---:|---:|
| 0 | 926100 | 21.000000000 | +0.17597450 |
| 1 | 926101 | 21.000022676 | +0.17409699 |
| 2 | 926102 | 21.000045351 | +0.17277963 |

Set a breakpoint at the line computing `code` in [the experiment](step02_waveform.py).
Inspect `x[first]`, `excerpt[0]` and `value` on the first iteration. All three
refer to the same height. A negative value means displacement below the digital
zero line. One height alone cannot establish loudness or pitch.

To connect with Step 01, simulate signed 16-bit PCM. The scale is $2^{15}=32768$.
For this first value, $0.17597450\times32768\approx5766.33$, which rounds to
5766. Dividing by 32768 gives approximately 0.17596436. This is a new conversion.

## 5 · Estimate a frequency with a ruler

The six orange dots in the middle panel are local maxima in six manually chosen
neighborhoods. Their offsets are 325, 668, 1022, 1377, 1723 and 2073.
There are five gaps between six peaks. Count the samples in all five gaps,
then divide by five to average out small variations.

$$\bar P=\frac{2073-325}{5}=349.6\ \text{samples per cycle}.$$

$$\bar T=\frac{349.6}{44{,}100}\ \text{s}\approx7.927\ \text{ms},
\qquad \hat f=\frac{1}{\bar T}=\frac{44{,}100}{349.6}\approx126.14\ \text{Hz}.$$

The bar indicates an average. The hat indicates an estimate. A fractional average
is possible even though every individual peak has an integer index.
This is a local repetition estimate for a voiced sound. Multiple peaks within
one cycle can mislead this simple method. The markers only appear for this example.

## Try it yourself

Predict the number of samples in a quieter 50 ms window, then compare the vertical
axis values with the first plot. The axes automatically adjust to the data.

```sh
.venv/bin/python -m experiments.step02_waveform --start 5
```

**Check** — Both windows contain 2,205 samples. The sample rate remains fixed
as the amplitude changes. In Step 03 we'll quantify the difference with RMS.
