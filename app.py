import streamlit as st
from pathlib import Path
import tempfile, zipfile, shutil, subprocess, json, re
from shorts_engine import make_shorts

st.set_page_config(page_title="AI Shorts Generator", page_icon="🎬", layout="wide")
st.title("🎬 AI Shorts Generator")
st.caption("Upload a long video → find engaging moments → create vertical short videos.")

with st.sidebar:
    st.header("Settings")
    clip_len = st.slider("Clip length (seconds)", 30, 60, 60, 5)
    max_clips = st.slider("Maximum shorts", 1, 20, 5)
    model_size = st.selectbox("Speech recognition model", ["tiny", "base", "small"], index=1)
    vertical = st.checkbox("Convert to vertical 9:16", value=True)
    subtitles = st.checkbox("Burn subtitles into video", value=True)
    st.caption("Processing runs on the server where this app is hosted. Large videos need sufficient RAM, CPU and disk space.")

uploaded = st.file_uploader("Upload a video", type=["mp4", "mov", "mkv", "webm", "avi"])
if uploaded:
    st.video(uploaded)
    if st.button("✨ Find moments & create shorts", type="primary", use_container_width=True):
        work = Path(tempfile.mkdtemp(prefix="shorts_"))
        input_path = work / uploaded.name
        input_path.write_bytes(uploaded.getbuffer())
        output_dir = work / "shorts"
        progress = st.progress(0, text="Starting...")
        log = st.empty()
        try:
            def update(p, message):
                progress.progress(min(max(int(p), 0), 100), text=message)
                log.info(message)

            results = make_shorts(
                input_path=input_path,
                output_dir=output_dir,
                clip_len=clip_len,
                max_clips=max_clips,
                model_size=model_size,
                vertical=vertical,
                subtitles=subtitles,
                progress=update,
            )
            if not results:
                st.error("No suitable speech segments were found. Try another video or a smaller speech model.")
            else:
                st.success(f"Created {len(results)} short video(s).")
                zip_path = work / "shorts_bundle.zip"
                with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
                    for item in results:
                        z.write(item, arcname=item.name)
                st.download_button("⬇️ Download all shorts (ZIP)", zip_path.read_bytes(),
                                   file_name="ai_shorts.zip", mime="application/zip",
                                   use_container_width=True)
                for item in results:
                    st.subheader(item.name)
                    st.video(str(item))
                    st.download_button(f"Download {item.name}", item.read_bytes(),
                                       file_name=item.name, mime="video/mp4", key=item.name)
        except Exception as e:
            st.error(f"Something went wrong: {e}")
            st.code("Check that FFmpeg is installed and the video format is supported.")
        finally:
            # Keep outputs in session only while app process is alive; temp cleanup is deferred.
            pass
else:
    st.info("Choose an MP4, MOV, MKV, WEBM or AVI file to get started.")
st.divider()
st.caption("MVP note: moment selection currently uses transcript-based scoring (questions, emphasis words and complete speech chunks). It is a practical first version, not a guarantee that every selected moment is viral-worthy.")
