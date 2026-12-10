# AI Shorts Generator (free MVP)

A browser-based Streamlit app that transcribes a long video, ranks candidate moments using transcript heuristics, and exports vertical MP4 shorts with optional burned-in subtitles.

## Run locally

1. Install Python 3.10 or newer.
2. Install FFmpeg and make sure `ffmpeg` is available on PATH.
   - Windows: install FFmpeg and add its `bin` folder to PATH.
   - macOS: `brew install ffmpeg`
   - Ubuntu/Debian: `sudo apt install ffmpeg`
3. In this project folder:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

4. Open the local URL shown in the terminal (usually http://localhost:8501).

## Free web deployment

You can try deploying this repository to Streamlit Community Cloud. Add all project files to a GitHub repository, then create an app at https://share.streamlit.io/.

Important: free hosted environments have limited memory, CPU, storage and execution time. Whisper models and long videos may exceed those limits. For reliable processing of large files, use a machine/server you control. Uploaded files are processed by the server running the app.

## Current MVP limitations

- "AI selection" is currently transcript-based scoring, not a trained viral-content model or a generative AI API.
- It works best when speech is clear. The `tiny` and `base` Whisper models are lighter; `small` is more accurate but slower.
- Subtitles depend on FFmpeg's subtitles filter and may require FFmpeg to be built with libass.
- The vertical crop is center-crop. Smart face tracking, speaker detection, animated captions, language selection and user accounts are future improvements.
- The app is a starter project, not a hosted public service. You must deploy it to make it available to other people.

## Privacy

Videos are written to temporary server storage during processing. For a public deployment, add authentication, upload limits, automatic cleanup and a clear privacy notice before inviting users.
