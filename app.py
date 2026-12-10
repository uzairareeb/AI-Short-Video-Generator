import streamlit as st
from pathlib import Path
import tempfile
import zipfile
from shorts_engine import make_shorts
from modules.youtube_source import parse_youtube_url

st.set_page_config(
    page_title="AI Shorts Studio",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Premium dark interface
st.markdown("""
<style>
:root { color-scheme: dark; }
.stApp { background: radial-gradient(circle at 12% 0%, #24123e 0, #101018 34%, #09090d 75%); }
[data-testid="stHeader"] { background: rgba(0,0,0,0); }
.block-container { max-width: 1450px; padding-top: 2rem; padding-bottom: 3rem; }
[data-testid="stSidebar"] { background: linear-gradient(180deg,#15121f,#0d0d13); border-right: 1px solid #302342; }
.hero { padding: 1.5rem 1.7rem; border: 1px solid #3a2854; border-radius: 22px;
        background: linear-gradient(120deg,rgba(112,45,190,.28),rgba(20,20,30,.94) 58%,rgba(250,204,21,.08)); }
.eyebrow { color:#d8b4fe; font-size:.78rem; font-weight:800; letter-spacing:.16em; text-transform:uppercase; }
.hero h1 { margin:.25rem 0 .3rem 0; font-size:2.5rem; font-weight:900; letter-spacing:-.04em; }
.hero p { color:#c6c3d0; margin:0; font-size:1rem; }
.gold { color:#facc15; }
.section-title { font-size:1.2rem; font-weight:800; margin:.5rem 0 .8rem; }
.panel { border:1px solid #30283d; background:rgba(22,20,30,.82); padding:1rem 1.1rem; border-radius:16px; }
.metric { border:1px solid #342747; background:#171420; padding: .9rem; border-radius:14px; }
.metric b { font-size:1.35rem; color:#facc15; }
div.stButton > button[kind="primary"] { background:linear-gradient(90deg,#7c3aed,#a855f7); border:0; color:white; font-weight:800; border-radius:12px; min-height:3rem; }
div.stDownloadButton > button { border:1px solid #6b4b91; border-radius:10px; }
.stProgress > div > div > div > div { background:linear-gradient(90deg,#7c3aed,#facc15); }
div[data-testid="stFileUploader"] { border:1px dashed #8060a5; border-radius:14px; padding:.5rem; background:#15121d; }
small, .muted { color:#aaa4b8; }
</style>
""", unsafe_allow_html=True)

for key, default in [("shorts_results", []), ("shorts_zip", None), ("source_hint", "")]:
    if key not in st.session_state:
        st.session_state[key] = default

with st.sidebar:
    st.markdown("## 🎬 **AI Shorts**")
    st.caption("V3 · CREATOR STUDIO")
    st.markdown("---")
    st.markdown("### ⚙️ Processing settings")
    duration_mode = st.radio("Clip duration", ["30 seconds", "60 seconds", "Custom"], index=1)
    if duration_mode == "30 seconds":
        clip_len = 30
    elif duration_mode == "60 seconds":
        clip_len = 60
    else:
        clip_len = st.number_input("Custom duration", min_value=10, max_value=180, value=45, step=5)
    max_clips = st.slider("Maximum shorts", 1, 20, 5)
    model_size = st.selectbox(
        "Speech recognition model", ["tiny", "base", "small"],
        index=1, help="Small is usually more accurate but slower and uses more memory."
    )
    st.markdown("---")
    st.markdown("### 🎨 Export & captions")
    vertical = st.checkbox("Vertical 9:16 · 1080 × 1920", value=True)
    subtitles = st.checkbox("Burn animated captions", value=True)
    st.selectbox("Caption preset", ["Hormozi — white words + yellow highlight"], index=0, disabled=not subtitles)
    output_quality = st.selectbox("Video quality", ["High (CRF 19)", "Balanced (CRF 22)"], index=0)
    st.caption("High-quality rendering takes longer and uses more CPU.")
    st.markdown("---")
    st.caption("Your uploaded video is processed by this app's server. Avoid uploading private footage unless you trust the hosting environment.")

st.markdown("""
<div class="hero">
  <div class="eyebrow">AI-powered creator workspace · version 3.0</div>
  <h1>Turn long videos into <span class="gold">scroll-stopping</span> Shorts.</h1>
  <p>Find strong moments, create vertical clips, and export polished videos with bold animated captions.</p>
</div>
""", unsafe_allow_html=True)

m1, m2, m3 = st.columns(3)
with m1:
    st.markdown('<div class="metric"><b>1080p</b><br><span class="muted">Full HD vertical export</span></div>', unsafe_allow_html=True)
with m2:
    st.markdown('<div class="metric"><b>9:16</b><br><span class="muted">Shorts-ready format</span></div>', unsafe_allow_html=True)
with m3:
    st.markdown('<div class="metric"><b>AI</b><br><span class="muted">Transcript-based highlights</span></div>', unsafe_allow_html=True)

st.markdown('<div class="section-title">01 · Choose your video source</div>', unsafe_allow_html=True)
source_tab, upload_tab = st.tabs(["🔗  YouTube link preview", "📁  Upload a video"])
uploaded = None
with source_tab:
    url_col, help_col = st.columns([3, 2])
    with url_col:
        youtube_url = st.text_input("YouTube video URL", placeholder="https://www.youtube.com/watch?v=...", label_visibility="collapsed")
    with help_col:
        st.caption("Paste a public YouTube link to preview it.")
    if youtube_url:
        try:
            video_id = parse_youtube_url(youtube_url)
            st.video(f"https://www.youtube.com/watch?v={video_id}")
            st.info("Preview ready. To create clips, upload the original video file or an authorized media file in the Upload a video tab. This app does not download YouTube streams.")
        except ValueError as exc:
            st.error(str(exc))
with upload_tab:
    uploaded = st.file_uploader(
        "Drop your video here or browse files",
        type=["mp4", "mov", "mkv", "webm", "avi"],
        key="video_upload",
        help="Supported formats: MP4, MOV, MKV, WEBM and AVI."
    )
    if uploaded:
        st.video(uploaded.getvalue())

if uploaded:
    st.success(f"Ready to process: **{uploaded.name}** · {uploaded.size / (1024 * 1024):.1f} MB")
    st.markdown('<div class="section-title">02 · Create your Shorts</div>', unsafe_allow_html=True)
    st.caption(f"Settings: {int(clip_len)}s clips · up to {max_clips} clips · {'animated captions' if subtitles else 'no captions'} · {output_quality}")
    process = st.button("✨  Analyze video & generate Shorts", type="primary", use_container_width=True)
else:
    process = False
    st.info("Upload a video file to enable processing. YouTube links currently provide preview only; authorized media files are required for editing.")

if process and uploaded:
    st.session_state["shorts_results"] = []
    st.session_state["shorts_zip"] = None
    work = Path(tempfile.mkdtemp(prefix="shorts_v3_"))
    input_path = work / Path(uploaded.name).name
    input_path.write_bytes(uploaded.getbuffer())
    output_dir = work / "shorts"
    progress = st.progress(0, text="Preparing your video...")
    log = st.empty()
    try:
        def update(p, message):
            progress.progress(min(max(int(p), 0), 100), text=message)
            log.info(message)

        results = make_shorts(
            input_path=input_path, output_dir=output_dir, clip_len=int(clip_len),
            max_clips=max_clips, model_size=model_size, vertical=vertical,
            subtitles=subtitles, progress=update, output_quality=output_quality,
            caption_style="Hormozi — animated words",
        )
        saved = []
        zip_path = work / "shorts_bundle.zip"
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as archive:
            for idx, item in enumerate(results, 1):
                data = item["path"].read_bytes()
                name = item["path"].name
                saved.append({
                    "name": name, "data": data, "title": item["title"],
                    "score": item["score"], "start": item["start"], "end": item["end"]
                })
                archive.writestr(name, data)
        st.session_state["shorts_results"] = saved
        st.session_state["shorts_zip"] = zip_path.read_bytes()
        st.success(f"Created {len(saved)} short video(s).")
    except Exception as exc:
        st.error(f"Processing failed: {exc}")
        with st.expander("Technical details"):
            st.exception(exc)

if st.session_state["shorts_results"]:
    st.markdown('<div class="section-title">03 · Your generated Shorts</div>', unsafe_allow_html=True)
    st.download_button(
        "⬇️  Download all Shorts · ZIP", data=st.session_state["shorts_zip"],
        file_name="ai_shorts_v3.zip", mime="application/zip",
        key="download_all_shorts", on_click="ignore", use_container_width=True
    )
    for idx, item in enumerate(st.session_state["shorts_results"]):
        with st.container(border=True):
            title_col, score_col = st.columns([4, 1])
            with title_col:
                st.markdown(f"**{idx + 1:02d} · {item['title']}**")
                st.caption(f"{item['end'] - item['start']:.0f}s · Source time {item['start']:.1f}s–{item['end']:.1f}s")
            with score_col:
                st.metric("Highlight score", f"{item['score']}/100")
            st.video(item["data"], format="video/mp4")
            st.download_button(
                "⬇️ Download MP4", data=item["data"], file_name=item["name"],
                mime="video/mp4", key=f"download_short_{idx}", on_click="ignore"
            )
    if st.button("Clear generated videos", key="clear_shorts"):
        st.session_state["shorts_results"] = []
        st.session_state["shorts_zip"] = None
        st.rerun()

st.markdown("---")
st.caption("V3 highlight scores remain heuristic estimates, not predictions of virality. Vertical framing currently uses a centered crop; automatic face tracking is a separate future upgrade. YouTube links are preview-only; no YouTube media downloading is performed.")
