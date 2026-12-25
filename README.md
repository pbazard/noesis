# Noesis ASR

Open [Lesson 03 — Energy, RMS and dBFS](experiments/03_energy.md) and run **Phase I • 03 Energy, RMS and dBFS** with F5.

Open [Lesson 02 — Your voice waveform](experiments/02_waveform.md) and run **Phase I • 02 Your voice waveform** with F5.

For the prerequisite, start with [Lesson 01 — From sound to integers](experiments/01_acquisition.md).
In VS Code, choose **Phase I • 01 Sampling and quantization** under Run and Debug and press F5.
Use the terminal commands in the lesson to vary one parameter at a time.

## Phase I learning path

| Step | Topic | Question |
|---|---|---|
| 01 | Acquisition | How does a microphone signal become integers? |
| 02 | Waveforms | How do we read and plot real PCM samples? |
| 03 | Energy | How do RMS and decibels describe signal level changes? |
| 04 | Frequency | How do sinusoids and complex numbers represent sound? |
| 05 | DFT | How much of each frequency is present? |
| 06 | FFT | How can we reuse calculations? |
| 07 | Windows | Why do frame boundaries matter? |
| 08 | STFT | How do frequencies change with time? |
| 09 | Spectrogram | How do we display power over time? |
| 10 | Mel filters | How do we group frequency bins? |
| 11 | Log-Mel | What does the encoder receive? |
| 12 | Voice activity | How can we locate speech? |

Steps 01–03 are implemented. Steps 04–12 are planned.
The experiments call our own code in `noesis_asr/audio` and `noesis_asr/dsp`. Future lessons will add spectral features. The `neural` and `decoding` packages are reserved for later phases.
The independent Whisper baseline still performs its own preprocessing.

## Whisper baseline

Open this folder in VS Code. Press F5 with **ASR • Score demo** selected.
The integrated terminal shows the transcript, timestamps, processing time and word error rate.
The demo uses synthetic English speech. Its score says little about noisy recordings.

## Transcribe a recording

Put a file in `data/audio/`. Choose **ASR • Transcribe file** in Run and Debug
and enter its relative path. To save JSON, use the integrated terminal.

```sh
.venv/bin/python asr.py data/audio/interview.m4a > outputs/interview.json
.venv/bin/python -m unittest discover -v
```

Add `--language fr` to specify French or omit it for language detection.
Use `--reference data/references/interview.txt` for word error rate.
Model downloads require internet on first use. Set `HF_HUB_OFFLINE=1` for cached models.

## Where to work

- `asr.py` handles command-line arguments and JSON output.
- `noesis_asr/baseline/whisper.py` handles speech detection, recognition and timing.
- `noesis_asr/metrics.py` implements word error rate.
- `tests/` contains offline unit tests.

Git ignores recordings, outputs and reference files except demo.txt in the designated folders.
Keep personal data out of source files.

## Recreate the environment on macOS

With uv installed, run these commands from the project root.
PyAV 16.1 is pinned because version 19 rejected faster-whisper's metadata_errors argument.

```sh
uv sync --locked
say -v Samantha -f data/references/demo.txt -o data/audio/demo.aiff
.venv/bin/python asr.py data/audio/demo.aiff --language en --reference data/references/demo.txt
```

Select `.venv/bin/python` in VS Code if prompted.
