# AI Shorts Generator — Advanced MVP 2.0

A Streamlit application that transcribes an uploaded video, ranks candidate moments using transparent transcript heuristics, and exports vertical MP4 shorts with optional burned-in subtitles.

## Features

- Video upload: MP4, MOV, MKV, WEBM and AVI.
- YouTube URL validation and privacy-enhanced preview.
- 30-second, 60-second and custom clip durations (10–180 seconds).
- Faster-Whisper transcription.
- Transcript-based highlight ranking with an estimated score.
- FFmpeg vertical 9:16 conversion and H.264/AAC MP4 export.
- Per-clip playback/download and ZIP download.

## Important YouTube source limitation

The YouTube URL feature currently validates and previews a video; it does **not** download YouTube media. A URL alone does not provide this app with a media file to edit. To create clips, upload the original video file or a file obtained through an authorized download/source workflow. Respect YouTube's Terms, copyright, and the rights holder's permissions.

## Run locally

1. Install Python 3.10 or newer.
2. Install FFmpeg and ensure both `ffmpeg` and `ffprobe` are on PATH.
   - Windows: install FFmpeg and add its `bin` folder to PATH.
   - macOS: `brew install ffmpeg`
   - Ubuntu/Debian: `sudo apt install ffmpeg`
3. In this project folder:

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Deployment notes

Streamlit Community Cloud has limited memory, CPU, disk and execution time. Whisper models and long videos may exceed those limits. Use a server you control for larger workloads. Uploaded videos are processed on the server running the app; add authentication, upload limits, cleanup and a privacy notice before public launch.

## Current limitations

- Highlight ranking is heuristic, not a trained virality model or an LLM-based semantic ranking system.
- The displayed score is a relative estimate among selected candidates, not a prediction of views or engagement.
- Vertical conversion uses center crop; face/speaker tracking is not implemented.
- URL preview does not fetch the underlying YouTube media.
- Subtitle appearance is basic SRT burn-in; animated word-level captions are not implemented.
