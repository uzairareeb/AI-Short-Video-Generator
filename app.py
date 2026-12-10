import streamlit as st
from pathlib import Path
import tempfile
import zipfile
from shorts_engine import make_shorts
from modules.youtube_source import parse_youtube_url, youtube_embed_url

st.set_page_config(page_title="AI Shorts Generator", page_icon="🎬", layout="wide")
st.title("🎬 AI Shorts Generator")
st.caption("Turn long videos into engaging vertical clips with transcript-based AI-assisted selection.")

for key, default in [("shorts_results", []), ("shorts_zip", None), ("source_hint", "")]:
    if key not in st.session_state:
        st.session_state[key] = default

with st.sidebar:
    st.header("⚙️ Processing settings")
    duration_mode = st.radio("Clip duration", ["30 seconds", "60 seconds", "Custom"], index=1)
    if duration_mode == "30 seconds":
        clip_len = 30
    elif duration_mode == "60 seconds":
        clip_len = 60
    else:
        clip_len = st.number_input("Custom duration (seconds)", min_value=10, max_value=180, value=45, step=5)
    max_clips = st.slider("Maximum shorts", 1, 20, 5)
    model_size = st.selectbox("Speech recognition model", ["tiny", "base", "small"], index=1,
                              help="Larger models may be more accurate but require more memory and processing time.")
    vertical = st.checkbox("Convert to vertical 9:16", value=True)
    subtitles = st.checkbox("Burn subtitles into video", value=True)
    st.caption("Processing runs on the server. Large videos need sufficient RAM, CPU and disk space.")

st.subheader("1. Choose your video source")
source_tab, upload_tab = st.tabs(["🔗 YouTube link", "📁 Upload video"])
with source_tab:
    youtube_url = st.text_input("Paste a YouTube video URL", placeholder="https://www.youtube.com/watch?v=...")
    if youtube_url:
        try:
            video_id = parse_youtube_url(youtube_url)
            st.video(f"https://www.youtube.com/watch?v={video_id}")
            st.info("YouTube preview is ready. To create clips, also provide the original video file or a media file you are authorized to process below. This app does not download YouTube streams.")
        except ValueError as exc:
            st.error(str(exc))

with upload_tab:
    uploaded = st.file_uploader("Upload the video file to process", type=["mp4", "mov", "mkv", "webm", "avi"], key="video_upload")
    if uploaded:
        st.video(uploaded.getvalue())

if uploaded:
    st.caption(f"Selected file: {uploaded.name} · {uploaded.size / (1024 * 1024):.1f} MB")
    process = st.button("✨ Analyze video & create shorts", type="primary", use_container_width=True)
else:
    process = False
    st.warning("A YouTube link can be previewed here, but processing needs an authorized video file. Upload the original/exported file to continue.")

if process and uploaded:
    st.session_state["shorts_results"] = []
    st.session_state["shorts_zip"] = None
    work = Path(tempfile.mkdtemp(prefix="shorts_"))
    safe_name = Path(uploaded.name).name
    input_path = work / safe_name
    input_path.write_bytes(uploaded.getbuffer())
    output_dir = work / "shorts"
    progress = st.progress(0, text="Starting...")
    log = st.empty()
    try:
        def update(p, message):
            progress.progress(min(max(int(p), 0), 100), text=message)
            log.info(message)

        results = make_shorts(
            input_path=input_path, output_dir=output_dir, clip_len=int(clip_len),
            max_clips=max_clips, model_size=model_size, vertical=vertical,
            subtitles=subtitles, progress=update,
        )
        saved = []
        zip_path = work / "shorts_bundle.zip"
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as archive:
            for idx, item in enumerate(results, 1):
                data = item["path"].read_bytes()
                name = item["path"].name
                saved.append({"name": name, "data": data, "title": item["title"],
                              "score": item["score"], "start": item["start"], "end": item["end"]})
                archive.writestr(name, data)
        st.session_state["shorts_results"] = saved
        st.session_state["shorts_zip"] = zip_path.read_bytes()
        st.success(f"Created {len(saved)} short video(s).")
    except Exception as exc:
        st.error(f"Processing failed: {exc}")
        with st.expander("Technical details"):
            st.exception(exc)

if st.session_state["shorts_results"]:
    st.divider()
    st.subheader("2. Your generated shorts")
    st.download_button("⬇️ Download all shorts (ZIP)", data=st.session_state["shorts_zip"],
                       file_name="ai_shorts.zip", mime="application/zip",
                       key="download_all_shorts", on_click="ignore", use_container_width=True)
    for idx, item in enumerate(st.session_state["shorts_results"]):
        with st.container(border=True):
            st.markdown(f"**{idx + 1}. {item['title']}**")
            col1, col2 = st.columns([3, 1])
            with col1:
                st.caption(f"Estimated highlight score: {item['score']}/100 · {item['end'] - item['start']:.0f}s clip")
            with col2:
                st.download_button("Download MP4", data=item["data"], file_name=item["name"],
                                   mime="video/mp4", key=f"download_short_{idx}", on_click="ignore")
            st.video(item["data"], format="video/mp4")
    if st.button("Clear generated videos", key="clear_shorts"):
        st.session_state["shorts_results"] = []
        st.session_state["shorts_zip"] = None
        st.rerun()

st.divider()
st.caption("Highlight scores are heuristic estimates based on transcript signals. They are not measured virality predictions. Smart face tracking and generative AI ranking are planned upgrades.")
