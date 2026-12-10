# AI Shorts Generator — V3 Premium Creator Studio

A Streamlit application for creating vertical short-form clips from an uploaded video. V3 refreshes the interface with a premium dark theme, uses Faster-Whisper word timestamps for bold white/yellow karaoke-style captions, and exports MP4 video with H.264/AAC.

## V3 features
- Premium dark Streamlit creator dashboard.
- Video upload: MP4, MOV, MKV, WEBM and AVI.
- YouTube URL validation and privacy-enhanced preview (preview only; no stream downloading).
- 30-second, 60-second and custom clip durations (10–180 seconds).
- Faster-Whisper transcription and transcript-heuristic highlight ranking.
- Optional 9:16 vertical 1080×1920 output.
- Hormozi-inspired bold captions with timed yellow word highlighting (when Whisper word timestamps are available).
- High-quality H.264 export (CRF 19, fast preset), AAC 192 kbps audio and fast-start MP4.
- Per-clip playback/download and ZIP download.

## Important limitations
- YouTube URL feature validates and previews a video; it does not retrieve/download the underlying media. Upload the original video or an authorized media file to create clips.
- Highlight ranking is heuristic, not a trained virality model or LLM-based semantic ranking.
- The current vertical framing is a centered crop. Automatic face/speaker tracking is not included in this build.
- Animated word highlighting depends on word timestamps returned by the speech recognition model; if unavailable, the caption falls back to a static segment subtitle.
- Streamlit Community Cloud has limited CPU, memory, disk and execution time. Large videos or Whisper models may exceed those limits.

## Run locally
1. Install Python 3.10 or newer.
2. Install FFmpeg and ensure `ffmpeg` and `ffprobe` are on PATH.
3. In the project folder:

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Deployment
Push the project files to the connected GitHub repository. Streamlit Community Cloud will detect the commit and redeploy. Keep API keys and secrets out of GitHub. Uploaded media is processed on the app server; use appropriate privacy, upload-size and retention controls before making the app public.
