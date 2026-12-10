from pathlib import Path
import re
import subprocess
from modules.caption_engine import make_hormozi_ass

HOOK_WORDS = {
    "secret", "mistake", "important", "surprising", "shocking", "never",
    "always", "why", "how", "best", "worst", "truth", "reason",
    "amazing", "actually", "problem", "solution", "tip", "lesson",
    "because", "remember", "imagine", "first", "finally", "free",
    "learn", "discover", "powerful", "change", "easy", "simple",
    "secret", "गलती", "क्यों", "कैसे", "जरूरी", "सच", "तरीका",
    "important", "zabardast", "kyun", "kaise", "galti", "sach",
}


def run(cmd):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if p.returncode:
        raise RuntimeError(p.stderr[-3500:] or "FFmpeg command failed")
    return p.stdout


def get_duration(path):
    """Read media duration with ffprobe."""
    cmd = [
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path),
    ]
    value = run(cmd).strip()
    try:
        return float(value)
    except ValueError as exc:
        raise RuntimeError("Could not read video duration. Check that FFmpeg/FFprobe supports this file.") from exc


def transcribe(path, model_size, progress):
    try:
        from faster_whisper import WhisperModel
    except ImportError as exc:
        raise RuntimeError("faster-whisper is not installed. Check requirements.txt.") from exc
    progress(10, "Loading speech recognition model...")
    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, _ = model.transcribe(
        str(path), vad_filter=True, word_timestamps=True,
        condition_on_previous_text=False,
    )
    results = []
    for seg in segments:
        text = (seg.text or "").strip()
        if not text:
            continue
        words = []
        for word in (getattr(seg, "words", None) or []):
            if word.start is None or word.end is None:
                continue
            words.append({
                "start": float(word.start),
                "end": float(word.end),
                "word": (word.word or "").strip(),
            })
        results.append({
            "start": float(seg.start), "end": float(seg.end),
            "text": text, "words": words,
        })
    return results


def score_text(text):
    """Transparent transcript heuristic; not a prediction of actual virality."""
    words = re.findall(r"[\w']+", text.lower(), flags=re.UNICODE)
    if not words:
        return 0.0
    score = min(len(words), 45) * 0.22
    score += sum(1.5 for w in words if w in HOOK_WORDS)
    score += 1.5 if "?" in text else 0
    score += 1.0 if "!" in text else 0
    score += 0.7 if any(w in text.lower() for w in ["you", "your", "aap", "tum", "apko", "आप", "तुम"]) else 0
    # Reward a reasonably complete thought, while avoiding very long transcript blocks.
    if 18 <= len(words) <= 110:
        score += 2.0
    return round(score, 2)


def score_to_percent(score, max_score=None):
    # Fixed heuristic scale keeps scores comparable between different videos.
    return max(1, min(99, round(score / 35.0 * 100))) if score > 0 else 0


def choose_windows(segments, clip_len, max_clips):
    if not segments:
        return []
    duration = max(s["end"] for s in segments)
    candidates = []
    # Use transcript segment starts as candidate boundaries and score the full window.
    for seg in segments:
        start = max(0.0, seg["start"] - min(2.0, clip_len * 0.08))
        end = min(duration, start + clip_len)
        if end - start < min(12, clip_len * 0.5):
            continue
        overlapping = [s for s in segments if s["start"] < end and s["end"] > start]
        text = " ".join(s["text"] for s in overlapping)
        if not text.strip():
            continue
        coverage = len(overlapping)
        raw_score = score_text(text) + min(coverage, 15) * 0.25
        candidates.append((raw_score, start, end, text))

    candidates.sort(key=lambda x: x[0], reverse=True)
    chosen = []
    for item in candidates:
        _, start, end, _ = item
        # Prevent duplicate/near-duplicate clips with a 5-second separation.
        if all(end + 5 <= a or start >= b + 5 for _, a, b, _ in chosen):
            chosen.append(item)
        if len(chosen) >= max_clips:
            break
    chosen.sort(key=lambda x: x[1])
    if not chosen:
        return []
    return [
        {"score": item[0], "score_percent": score_to_percent(item[0]),
         "start": item[1], "end": item[2], "text": item[3]}
        for item in chosen
    ]


def make_srt(segments, start, end, path):
    def stamp(sec):
        ms = int(round(sec * 1000))
        h, ms = divmod(ms, 3600000)
        m, ms = divmod(ms, 60000)
        s, ms = divmod(ms, 1000)
        return f"{h:02}:{m:02}:{s:02},{ms:03}"

    rows = []
    idx = 1
    for seg in segments:
        a = max(seg["start"], start)
        b = min(seg["end"], end)
        if b <= a:
            continue
        rows.extend([str(idx), f"{stamp(a-start)} --> {stamp(b-start)}", seg["text"], ""])
        idx += 1
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(rows), encoding="utf-8")
    return path.resolve()


def escape_filter_path(path):
    value = str(Path(path).resolve())
    value = value.replace("\\", "\\\\").replace(":", r"\:").replace("'", r"\'")
    return value


def make_title(text, index):
    words = re.findall(r"\S+", text)
    title = " ".join(words[:9]).strip(" .,!?:;-")
    if len(words) > 9:
        title += "…"
    return title or f"AI Short {index:02}"


def make_shorts(input_path, output_dir, clip_len=60, max_clips=5,
                model_size="base", vertical=True, subtitles=True, progress=None,
                output_quality="High (CRF 19)",
                caption_style="Hormozi — animated words"):
    progress = progress or (lambda p, m: None)
    input_path = Path(input_path).resolve()
    output_dir = Path(output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    duration = get_duration(input_path)
    if duration < 10:
        raise RuntimeError("Video is too short. Please use a video longer than 10 seconds.")
    if clip_len <= 0:
        raise ValueError("Clip duration must be greater than zero.")
    if clip_len > duration:
        clip_len = int(duration)

    segments = transcribe(input_path, model_size, progress)
    progress(35, "Scoring transcript moments...")
    windows = choose_windows(segments, clip_len, max_clips)
    outputs = []
    if not windows:
        raise RuntimeError("No suitable speech segments found. Try another video or a smaller speech model.")

    for i, item in enumerate(windows, 1):
        start, end = item["start"], item["end"]
        progress(40 + int(55 * i / max(1, len(windows))), f"Rendering short {i}/{len(windows)}...")
        out = output_dir / f"short_{i:02}.mp4"
        cmd = ["ffmpeg", "-y", "-ss", str(start), "-i", str(input_path),
               "-t", str(end-start), "-map", "0:v:0", "-map", "0:a?"]
        filters = []
        if vertical:
            filters.extend(["scale=1080:1920:force_original_aspect_ratio=increase", "crop=1080:1920"])
        if subtitles:
            ass_path = make_hormozi_ass(
                segments, start, end, output_dir / f"short_{i:02}.ass"
            )
            filters.append("subtitles=filename=" + escape_filter_path(ass_path))
        if filters:
            cmd += ["-vf", ",".join(filters)]
        crf = "19" if output_quality.startswith("High") else "22"
        cmd += ["-c:v", "libx264", "-preset", "fast", "-crf", crf,
                "-pix_fmt", "yuv420p", "-profile:v", "high",
                "-level", "4.1", "-c:a", "aac", "-b:a", "192k",
                "-ar", "48000", "-movflags", "+faststart", str(out)]
        run(cmd)
        if not out.is_file() or out.stat().st_size == 0:
            raise RuntimeError(f"FFmpeg did not create the output video: {out}")
        outputs.append({"path": out, "title": make_title(item["text"], i),
                        "score": item["score_percent"], "start": start, "end": end})
    progress(100, "Finished!")
    return outputs
