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
:root {
  color-scheme: dark;
  --bg: #0B0A12;
  --panel: #151321;
  --panel-2: #1C192A;
  --line: #302943;
  --text: #F7F4FC;
  --muted: #B8B1C8;
  --purple: #A78BFA;
  --purple-strong: #7C3AED;
  --yellow: #FACC15;
}
.stApp {
  background:
    radial-gradient(ellipse at 8% 0%, rgba(124,58,237,.20), transparent 34%),
    radial-gradient(ellipse at 95% 8%, rgba(250,204,21,.07), transparent 25%),
    var(--bg);
  color: var(--text);
}
[data-testid="stHeader"] { background: rgba(11,10,18,.78); }
[data-testid="stToolbar"] { right: 1rem; }
.block-container { max-width: 1280px; padding-top: 1.6rem; padding-bottom: 3.5rem; }
.stApp, .stApp p, .stApp label, .stApp li,
[data-testid="stMarkdownContainer"] { color: var(--text); }
[data-testid="stMarkdownContainer"] p { color: #D8D2E3; }
[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #171324 0%, #100E18 100%);
  border-right: 1px solid #342A49;
}
[data-testid="stSidebar"] * { color: #F0ECF7 !important; }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
[data-testid="stSidebar"] .stCaption { color: #BDB5CE !important; }
.hero {
  padding: 2.15rem 2.25rem;
  border: 1px solid rgba(167,139,250,.38);
  border-radius: 26px;
  background: linear-gradient(112deg, rgba(91,33,182,.34), rgba(23,19,35,.96) 57%, rgba(250,204,21,.10));
  box-shadow: 0 18px 55px rgba(0,0,0,.26);
  margin-bottom: 1.25rem;
}
.eyebrow { color: #D8B4FE; font-size: .76rem; font-weight: 850; letter-spacing: .18em; text-transform: uppercase; }
.hero h1 { color: #FAF8FF !important; margin: .65rem 0 .65rem; font-size: clamp(2rem, 4vw, 3.25rem); line-height: 1.08; font-weight: 900; letter-spacing: -.045em; }
.hero p { color: #D6CFE2 !important; margin: 0; font-size: 1.04rem; max-width: 760px; line-height: 1.65; }
.gold { color: #FACC15 !important; }
.section-title { color: #F8F5FF; font-size: 1.12rem; font-weight: 850; margin: 1.55rem 0 .8rem; letter-spacing: -.01em; }
.metric {
  border: 1px solid #382D50; background: linear-gradient(145deg,#1C192A,#14121D);
  padding: 1.1rem 1.15rem; border-radius: 18px; min-height: 94px;
  box-shadow: 0 8px 24px rgba(0,0,0,.16);
}
.metric b { font-size: 1.55rem; color: #FACC15; letter-spacing: -.03em; }
.metric .muted { color: #C5BED2 !important; font-size: .91rem; }
div[data-testid="stTabs"] button {
  color: #CFC7DD !important; font-weight: 750; border-radius: 10px 10px 0 0;
}
div[data-testid="stTabs"] button[aria-selected="true"] {
  color: #FACC15 !important; border-bottom-color: #A78BFA !important;
}
div[data-testid="stTextInput"] input, div[data-testid="stNumberInput"] input,
div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {
  background: #211D2E !important; color: #F8F5FF !important;
  border: 1px solid #514268 !important; border-radius: 12px !important;
}
div[data-testid="stTextInput"] input::placeholder { color: #A99FB9 !important; }
div[data-testid="stFileUploader"] {
  background: linear-gradient(145deg,#1B1728,#14111D);
  border: 1px dashed #8B6BC0; border-radius: 18px; padding: .9rem;
}
div[data-testid="stFileUploader"] section { background: transparent !important; }
div[data-testid="stFileUploader"] button {
  background: #2B2140 !important; color: #F8F5FF !important;
  border: 1px solid #7655A7 !important; border-radius: 10px !important;
}
div.stButton > button[kind="primary"] {
  background: linear-gradient(100deg,#7C3AED,#9B5DE5 62%,#B58AF5);
  border: 0; color: #FFFFFF !important; font-weight: 850; border-radius: 13px;
  min-height: 3.15rem; box-shadow: 0 8px 22px rgba(124,58,237,.28);
}
div.stButton > button, div.stDownloadButton > button {
  border: 1px solid #594274; border-radius: 12px; min-height: 2.7rem;
  color: #F8F5FF !important; background: #211B30;
}
div.stButton > button:hover, div.stDownloadButton > button:hover {
  border-color: #B99AF4; color: #FFFFFF !important; background: #302342;
}
.stProgress > div > div > div > div { background: linear-gradient(90deg,#7C3AED,#FACC15); }
[data-testid="stAlert"] { border-radius: 13px; border: 1px solid #403451; }
[data-testid="stMetric"] {
  background: #1A1725; border: 1px solid #3A304B; border-radius: 14px;
  padding: .75rem;
}
[data-testid="stMetricLabel"] { color: #C9C1D5 !important; }
[data-testid="stMetricValue"] { color: #FACC15 !important; }
[data-testid="stVideo"] { border: 1px solid #3B304D; border-radius: 16px; overflow: hidden; }
hr { border-color: #352B45 !important; }
small, .muted { color: #B8B1C8 !important; }
@media (max-width: 768px) {
  .block-container { padding: 1rem 1rem 2rem; }
  .hero { padding: 1.4rem; border-radius: 19px; }
  .hero h1 { font-size: 2rem; }
}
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
