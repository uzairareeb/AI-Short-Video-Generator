from pathlib import Path
import subprocess, re, math

HOOK_WORDS = {
    "secret", "mistake", "important", "surprising", "shocking", "never",
    "always", "why", "how", "best", "worst", "truth", "reason",
    "amazing", "actually", "problem", "solution", "tip", "lesson",
    "because", "remember", "imagine", "first", "finally"
}

def run(cmd):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if p.returncode:
        raise RuntimeError(p.stderr[-2500:] or "Command failed")
    return p.stdout

def transcribe(path, model_size, progress):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        raise RuntimeError("faster-whisper is not installed. Install dependencies from requirements.txt.")
    progress(10, "Loading speech recognition model...")
    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, info = model.transcribe(str(path), vad_filter=True, word_timestamps=False)
    out = []
    for s in segments:
        text = (s.text or "").strip()
        if text:
            out.append({"start": float(s.start), "end": float(s.end), "text": text})
    return out

def score_text(text):
    words = re.findall(r"[A-Za-z']+", text.lower())
    if not words:
        return 0
    score = min(len(words), 35) * 0.15
    score += sum(1.2 for w in words if w in HOOK_WORDS)
    score += 1.5 if "?" in text else 0
    score += 1.0 if "!" in text else 0
    score += 0.8 if any(w in text.lower() for w in ["you", "your", "aap", "tum", "apko"] ) else 0
    return score

def choose_windows(segments, clip_len, max_clips):
    if not segments:
        return []
    duration = max(s["end"] for s in segments)
    candidates = []
    # Candidate windows start at transcript segment boundaries, with a small lead-in.
    for seg in segments:
        start = max(0, seg["start"] - 2.0)
        end = min(duration, start + clip_len)
        if end - start < min(15, clip_len * 0.5):
            continue
        text = " ".join(s["text"] for s in segments if s["start"] < end and s["end"] > start)
        coverage = sum(1 for s in segments if s["start"] < end and s["end"] > start)
        score = score_text(text) + min(coverage, 12) * 0.2
        candidates.append((score, start, end, text))
    candidates.sort(reverse=True)
    chosen = []
    for item in candidates:
        _, start, end, _ = item
        # Avoid near-duplicate overlapping moments.
        if all(end <= a or start >= b for _, a, b, _ in chosen):
            chosen.append(item)
        if len(chosen) >= max_clips:
            break
    return sorted(chosen, key=lambda x: x[1])

def make_srt(segments, start, end, path):
    def stamp(sec):
        ms = int(round(sec * 1000))
        h, ms = divmod(ms, 3600000)
        m, ms = divmod(ms, 60000)
        s, ms = divmod(ms, 1000)
        return f"{h:02}:{m:02}:{s:02},{ms:03}"
    rows, idx = [], 1
    for seg in segments:
        a, b = max(seg["start"], start), min(seg["end"], end)
        if b <= a:
            continue
        rows.extend([str(idx), f"{stamp(a-start)} --> {stamp(b-start)}", seg["text"], ""])
        idx += 1
    path.write_text("\n".join(rows), encoding="utf-8")

def make_shorts(input_path, output_dir, clip_len=60, max_clips=5,
                model_size="base", vertical=True, subtitles=True, progress=None):
    progress = progress or (lambda p, m: None)
    output_dir.mkdir(parents=True, exist_ok=True)
    segments = transcribe(input_path, model_size, progress)
    progress(35, "Finding engaging moments...")
    windows = choose_windows(segments, clip_len, max_clips)
    outputs = []
    for i, (_, start, end, _) in enumerate(windows, 1):
        progress(40 + int(55 * i / max(1, len(windows))), f"Rendering short {i}/{len(windows)}...")
        out = output_dir / f"short_{i:02}.mp4"
        cmd = ["ffmpeg", "-y", "-ss", str(start), "-i", str(input_path),
               "-t", str(end-start), "-map", "0:v:0", "-map", "0:a?"]
        if vertical:
            vf = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"
            if subtitles:
                srt = output_dir / f"short_{i:02}.srt"
                make_srt(segments, start, end, srt)
                escaped = str(srt).replace("\\", "\\\\").replace(":", "\\:")
                vf += f",subtitles='{escaped}'"
            cmd += ["-vf", vf]
        elif subtitles:
            srt = output_dir / f"short_{i:02}.srt"
            make_srt(segments, start, end, srt)
            escaped = str(srt).replace("\\", "\\\\").replace(":", "\\:")
            cmd += ["-vf", f"subtitles='{escaped}'"]
        cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
                "-c:a", "aac", "-movflags", "+faststart", str(out)]
        run(cmd)
        outputs.append(out)
    progress(100, "Finished!")
    return outputs
