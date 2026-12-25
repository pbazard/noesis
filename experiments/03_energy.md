# 03 · How strong is your voice over 50 milliseconds?

Open Markdown preview with ⌘⇧V. Select **Phase I • 03 Energy, RMS and dBFS**
and press F5. Or run this from the Noesis folder.

```sh
.venv/bin/python -m experiments.step03_energy
```

[Step 02](02_waveform.md) measured how often the waveform repeated. Here we
keep the same samples and ask how large their excursions from zero are.
Imagine turning down playback gain by half. The peaks still arrive at the
same times. Which of our measurements will change?

![Two windows on the same scale and the level of all 526 frames](../outputs/step03_compare_5_21.png)

Look at the orange trace at 5 seconds. It looks flat beside the teal trace.
Zooming the vertical axis would reveal small fluctuations. We want a number
that describes their size without depending on the zoom.

## 1 · Define the frame

A frame here means a short slice chosen for analysis. AAC codec blocks have
their own lengths. We work on the decoded samples at their native rate.

| Symbol | Meaning | Example |
|---|---|---|
| $f_s$ | Sample rate | 44,100 samples per second |
| $D$ | Frame duration | 50 ms = 0.050 s |
| $N$ | Number of samples in a frame | $Df_s=2205$ |
| $n_0$ | First index in the recording | $21f_s=926100$ |
| $k$ | Index inside the frame | 0 through 2204 |
| $x[k]$ | Signed amplitude at index $n_0+k$ | $x[0]=0.175974503$ |

The two Python slices are `audio[220500:222705]` and `audio[926100:928305]`.
The stop index is excluded. We advance by one complete frame each time.
For the whole file, $1{,}159{,}830/2205=526$ frames, with no samples left over.
At 20 frames per second, the highlighted frames are numbers 100 and 420 counting
from zero. The plot marks each frame at its center, 25 ms after its start.

## 2 · Why the ordinary mean fails

For four measurements $[+0.5,-0.5,+0.5,-0.5]$, the arithmetic mean is zero.
Four zeros have the same mean. The first waveform has large excursions in
opposite directions that cancel. The mean is useful for measuring a constant
offset, but loses the size of those excursions.

Squaring makes both signs contribute positively. Doubling a sample gives
$(2x)^2=4x^2$. Compared with taking absolute values, squaring gives large
excursions more weight. A physical analogy is electrical power $v^2/R$ for
a voltage across a fixed resistance. Our samples are relative digital values.
The results describe digital signal strength, with no calibration to watts,
joules, sound pressure or perceived loudness.

## 3 · Work through four real samples

The Greek capital sigma means add the indicated terms. The lower limit gives
the first index and the upper limit gives the last included index.

$$E=\sum_{k=0}^{N-1}x[k]^2=x[0]^2+x[1]^2+\cdots+x[N-1]^2.$$

Start with only the first four values at 21 seconds. Here $N=4$.
Numbers are rounded for display. The code keeps full precision.

| $k$ | $x[k]$ | $x[k]^2$ | Running sum |
|---:|---:|---:|---:|
| 0 | 0.175974503 | 0.030967026 | 0.030967026 |
| 1 | 0.174096987 | 0.030309761 | 0.061276787 |
| 2 | 0.172779635 | 0.029852802 | 0.091129589 |
| 3 | 0.171267465 | 0.029332544 | 0.120462133 |

**Energy** is the final sum, $E=0.120462133$. Repeat the identical four
values twice and the sum doubles, simply because we observed twice as long.

**Mean square**, also called average signal power, divides out the count.

$$P=E/N=0.120462133/4=0.030115533.$$

**Root mean square** takes us back to amplitude units. Read the name from
right to left to get the order of operations. First square, then average,
then take the square root.

$$R=\sqrt{P}=\sqrt{0.030115533}=0.173538276.$$

A constant value of $R$ repeated four times has the same energy as these
samples because $4R^2=0.120462133$. That is the meaning of an equivalent
steady amplitude. The sign of a waveform cannot be recovered from RMS.

## 4 · Extend the calculation to the entire frame

![Signed samples, squares and cumulative energy](../outputs/step03_detail_21.png)

1. The orange lines show $+R$ and $-R$. Individual peaks can exceed them.
2. Each negative trough becomes a positive bump. The horizontal line is $P$.
3. At each step we add the next square. The curve can only rise or stay flat.
   The dashed line shows the accumulation for constant amplitude $R$.
   Both curves end at the same energy. Their slope per sample averages to $P$.

$$E=22.018297602,\quad P=\frac{22.018297602}{2205}=0.0099856225.$$

$$R=\sqrt{0.0099856225}=0.099928087.$$

Why did RMS drop from 0.173538 to 0.099928? The first four samples only
cover a high part of a cycle. The full window also includes zero crossings
and smaller amplitudes. Its signed mean is about −0.001224 despite an
absolute peak of 0.221256.

## 5 · Why logarithms, and why 20?

A logarithm answers an exponent question. If $10^b=a$, then $\log_{10}(a)=b$.
For example $0.1=10^{-1}$ and $0.01=10^{-2}$. Ratios that span several
orders of magnitude become small differences on a log scale.

We choose a full-scale peak amplitude $A_{ref}=1$ for normalized audio.
The corresponding power reference is $A_{ref}^2$. By definition, a power
ratio in decibels uses ten times its base-10 logarithm.

$$L=10\log_{10}\left(\frac{P}{A_{ref}^2}\right)
=10\log_{10}\left[\left(\frac{R}{A_{ref}}\right)^2\right]
=20\log_{10}\left(\frac{R}{A_{ref}}\right).$$

The middle expression means the log of the squared ratio. The exponent 2
comes out in front because $\log_{10}(z^2)=2\log_{10}(z)$ for positive $z$.

$$L_{21}=20\log_{10}(0.099928087/1)=20(-1.0003124)=-20.00625\ \text{dBFS}.$$

A negative level means the RMS is below the reference. Under this convention
a full-scale sine measured over whole cycles has RMS $1/\sqrt{2}$ and level
−3.01 dBFS. Exact digital silence has RMS zero. Since $\log_{10}(0)$ is undefined,
we use its limiting value $-\infty$ and only clip the display at −100 dBFS.

## 6 · Compare the two windows

| Measurement | 5.000–5.050 s | 21.000–21.050 s |
|---|---:|---:|
| Energy | 0.000160753 | 22.018298 |
| Mean square | 0.000000072904 | 0.0099856225 |
| RMS | 0.000270007 | 0.099928087 |
| RMS level | −71.37249 dBFS | −20.00625 dBFS |

Subtracting logarithms divides their arguments. The common reference cancels.

$$\Delta L=-20.00625-(-71.37249)=51.36624\ \text{dB}.$$

$$R_{21}/R_5=10^{\Delta L/20}\approx370.09.$$

The power ratio is $370.094^2\approx136{,}970$. This compares two specific
windows. A loud noise could also produce high RMS, so level alone cannot
prove that a frame contains speech.

## 7 · Reproduce it in VS Code

Open [energy.py](../noesis_asr/dsp/energy.py). Put a breakpoint on
`energy += x * x` with the condition `count < 4 and x > 0.15`. Press F5.
Use F10 to follow the running sum in section 3. The [experiment](step03_energy.py)
prints the four-sample result and the full frame separately.

Try another pair of starting times. The detail figure always follows the
second window. For non-grid starts, the colored dots represent your chosen
windows and may fall between the regular frame centers.

```sh
.venv/bin/python -m experiments.step03_energy --starts 8.5 14
.venv/bin/python -m unittest tests.test_energy -v
```

**Predict before running** — What happens if every sample is halved?

```python
from noesis_asr.audio.waveform import read_mono
from noesis_asr.dsp.energy import measure

rate, audio = read_mono("data/audio/voice-sample-96kbps.mp4")
voice = audio[21 * rate:21 * rate + 2205]
print(measure(voice))
print(measure(0.5 * voice))
```

<details><summary>Check the result</summary>

Energy and mean square divide by four. RMS divides by two. The change is
$20\log_{10}(0.5)=-6.0206$ dB, so the new level is about −26.03 dBFS.
The positions of the peaks remain unchanged.

</details>
