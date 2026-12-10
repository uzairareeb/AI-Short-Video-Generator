"""ASS subtitle generation for bold, word-highlighted short-form captions."""
from pathlib import Path
import re

def _ass_time(seconds):
    seconds = max(0.0, float(seconds))
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    cs = int(round((seconds - int(seconds)) * 100))
    if cs >= 100:
        s += 1
        cs = 0
    return f"{h}:{m:02}:{s:02}.{cs:02}"

def _clean(text):
    return re.sub(r"[{}]", "", str(text or "")).replace("\\", "")

def make_hormozi_ass(segments, clip_start, clip_end, path):
    """Create bold ASS captions with timed yellow word highlighting."""
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Hormozi,Arial,72,&H0000D7FF,&H00FFFFFF,&H00101010,&H99000000,-1,0,0,0,100,100,0,0,1,6,2,2,70,70,250,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    for seg in segments:
        words = seg.get("words") or []
        if not words:
            # Fallback: show the segment as a static caption when word timing is unavailable.
            a = max(float(seg["start"]), clip_start)
            b = min(float(seg["end"]), clip_end)
            txt = _clean(seg.get("text", ""))
            if b > a and txt:
                events.append(f"Dialogue: 0,{_ass_time(a-clip_start)},{_ass_time(b-clip_start)},Hormozi,,0,0,0,,{txt}")
            continue

        visible = []
        for word in words:
            wa = max(float(word.get("start", seg["start"])), clip_start)
            wb = min(float(word.get("end", seg["end"])), clip_end)
            token = _clean(word.get("word", ""))
            if wb > wa and token.strip():
                visible.append((wa, wb, token))
        # Keep each Whisper segment as a single readable animated caption line.
        if not visible:
            continue
        line_start = visible[0][0]
        line_end = visible[-1][1]
        karaoke = []
        for wa, wb, token in visible:
            duration_cs = max(1, int(round((wb-wa)*100)))
            karaoke.append(r"{\kf" + str(duration_cs) + "}" + token)
        events.append(
            f"Dialogue: 0,{_ass_time(line_start-clip_start)},{_ass_time(line_end-clip_start)},Hormozi,,0,0,0,,"
            + " ".join(karaoke)
        )
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(header + "\n".join(events) + "\n", encoding="utf-8")
    return out.resolve()
