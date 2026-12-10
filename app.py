import streamlit as st
from pathlib import Path
import tempfile, zipfile
from shorts_engine import make_shorts

st.set_page_config(page_title="AI Shorts Generator", page_icon="🎬", layout="wide")
st.title("🎬 AI Shorts Generator")
st.caption("Upload a long video → find engaging moments → create vertical short videos.")

for key, default in [("shorts_results", []), ("shorts_zip", None)]:
    if key not in st.session_state:
        st.session_state[key] = default

with st.sidebar:
    st.header("Settings")
    clip_len = st.slider("Clip length (seconds)", 30, 60, 60, 5)
    max_clips = st.slider("Maximum shorts", 1, 20, 5)
    model_size = st.selectbox("Speech recognition model", ["tiny", "base", "small"], index=1)
    vertical = st.checkbox("Convert to vertical 9:16", value=True)
    subtitles = st.checkbox("Burn subtitles into video", value=True)
    st.caption("Large videos need sufficient RAM, CPU and disk space.")

uploaded = st.file_uploader("Upload a video", type=["mp4", "mov", "mkv", "webm", "avi"])

if uploaded:
    st.video(uploaded.getvalue())
    if st.button("✨ Find moments & create shorts", type="primary", use_container_width=True):
        st.session_state["shorts_results"] = []
        st.session_state["shorts_zip"] = None
        work = Path(tempfile.mkdtemp(prefix="shorts_"))
        input_path = work / Path(uploaded.name).name
        input_path.write_bytes(uploaded.getbuffer())
        output_dir = work / "shorts"
        progress = st.progress(0, text="Starting...")
        log = st.empty()
        try:
            def update(p, message):
                progress.progress(min(max(int(p), 0), 100), text=message)
                log.info(message)

            results = make_shorts(
                input_path=input_path, output_dir=output_dir, clip_len=clip_len,
                max_clips=max_clips, model_size=model_size, vertical=vertical,
                subtitles=subtitles, progress=update,
            )
            saved = []
            zip_path = work / "shorts_bundle.zip"
            with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
                for item in results:
                    data = item.read_bytes()
                    saved.append({"name": item.name, "data": data})
                    z.writestr(item.name, data)
            st.session_state["shorts_results"] = saved
            st.session_state["shorts_zip"] = zip_path.read_bytes()
            if saved:
                st.success(f"Created {len(saved)} short video(s).")
            else:
                st.warning("No suitable speech segments were found. Try another video or a smaller speech model.")
        except Exception as e:
            st.error(f"Something went wrong: {e}")
            st.exception(e)

# Keep this display section OUTSIDE the processing button condition.
if st.session_state["shorts_results"]:
    st.divider()
    st.subheader("Your generated shorts")
    st.download_button(
        "⬇️ Download all shorts (ZIP)", data=st.session_state["shorts_zip"],
        file_name="ai_shorts.zip", mime="application/zip",
        key="download_all_shorts", on_click="ignore", use_container_width=True,
    )
    for idx, item in enumerate(st.session_state["shorts_results"]):
        st.markdown(f"**{item['name']}**")
        st.video(item["data"], format="video/mp4")
        st.download_button(
            f"Download {item['name']}", data=item["data"], file_name=item["name"],
            mime="video/mp4", key=f"download_short_{idx}", on_click="ignore",
        )
    if st.button("Clear generated videos", key="clear_shorts"):
        st.session_state["shorts_results"] = []
        st.session_state["shorts_zip"] = None
        st.rerun()

st.divider()
st.caption("MVP note: moment selection currently uses transcript-based scoring. This is a first version, not a guarantee that every selected moment will perform well.")
