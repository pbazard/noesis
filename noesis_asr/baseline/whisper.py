import time


def transcribe(audio, model_name="base", language=None, vad=True):
    """Return timestamped text and timing metrics from a local audio file."""
    from faster_whisper import WhisperModel

    model = WhisperModel(model_name, device="cpu", compute_type="int8")
    start = time.perf_counter()
    segments, info = model.transcribe(
        str(audio), language=language, task="transcribe",
        vad_filter=vad, beam_size=5, temperature=0.0,
    )
    rows = [{"start": s.start, "end": s.end, "text": s.text} for s in segments]
    elapsed = time.perf_counter() - start
    transcript = "".join(s["text"] for s in rows).strip()
    result = dict(text=transcript, language=info.language, segments=rows,
                  duration_seconds=info.duration, processing_seconds=elapsed,
                  real_time_factor=elapsed / info.duration if info.duration else None)
    return result
