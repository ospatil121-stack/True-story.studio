import os
import shutil
import tempfile
import streamlit as st

from config import LANGUAGES, STYLES, VIDEO_SIZES, STORY_TYPES
from story_engine import plan_video
from media_engine import build_assets
from video_engine import build_video

st.set_page_config(page_title="TrueStory Studio", page_icon="🎬", layout="wide")

st.title("🎬 TrueStory Studio")
st.caption("Turn your story or a true event into a video. Free for everyone.")

# ---------- Sidebar settings ----------
with st.sidebar:
    st.header("Video settings")
    story_type = st.selectbox("What kind of story?", STORY_TYPES)
    language = st.selectbox("Narration language", list(LANGUAGES.keys()))
    style = st.selectbox("Visual style", list(STYLES.keys()))
    size_name = st.selectbox("Video format", list(VIDEO_SIZES.keys()))
    scene_count = st.slider("Number of scenes", 3, 10, 5)
    lang_name, voice_a, voice_b = LANGUAGES[language]
    voice = st.radio("Voice", [voice_a, voice_b], format_func=lambda v: v.split("-")[2].replace("Neural", ""))
    speed = st.slider("Speaking speed", -20, 20, 0, step=5, format="%d%%")
    st.divider()
    st.caption("Videos about real events are labeled as dramatized. Please share only facts you know to be true.")

# ---------- Step 1: story ----------
story = st.text_area(
    "Write or paste your story (any language)",
    height=220,
    max_chars=4000,
    placeholder="Example: In 1947, my grandfather walked 300 kilometres to reach a new home...",
)

consent = True
if story_type == "True event / history":
    consent = st.checkbox(
        "I confirm this is based on real events as I know them, and I am not making false claims about any real person."
    )

if st.button("Step 1: Create scene plan", type="primary", disabled=not story.strip() or not consent):
    with st.spinner("Reading your story and planning scenes..."):
        try:
            plan = plan_video(story, lang_name, story_type, scene_count)
            st.session_state["plan"] = plan
            st.session_state.pop("video_path", None)
        except Exception as e:
            st.error(f"Could not plan the video. Please try again. ({e})")

# ---------- Step 2: review plan ----------
plan = st.session_state.get("plan")
if plan:
    if plan.get("blocked"):
        st.error("This story cannot be made into a video.")
        st.write(plan.get("block_reason", ""))
        st.stop()

    st.subheader(plan["title"])
    for flag in plan.get("risk_flags", []):
        st.warning(f"Sensitive content: {flag}. Please double check your facts before sharing.")

    st.write("Review and edit the narration for each scene:")
    for i, scene in enumerate(plan["scenes"]):
        with st.expander(f"Scene {i + 1}", expanded=(i == 0)):
            scene["narration"] = st.text_area("Narration", scene["narration"], key=f"n{i}")
            scene["image_prompt"] = st.text_area("Image idea (English)", scene["image_prompt"], key=f"p{i}")

    # ---------- Step 3: generate ----------
    if st.button("Step 2: Generate video", type="primary"):
        workdir = tempfile.mkdtemp(prefix="truestory_")
        size = VIDEO_SIZES[size_name]
        progress = st.progress(0.0, text="Starting...")
        try:
            assets = build_assets(
                plan, STYLES[style], size, voice, workdir,
                rate=f"{speed:+d}%",
                progress=lambda p, msg: progress.progress(p * 0.8, text=msg),
            )
            progress.progress(0.85, text="Joining scenes into a video...")
            label = None if story_type == "My personal story" else (
                "Dramatized based on a true event" if story_type == "True event / history" else "Fictional story"
            )
            out = os.path.join(workdir, "video.mp4")
            build_video(assets, size, out, label=label)
            st.session_state["video_path"] = out
            progress.progress(1.0, text="Done!")
        except Exception as e:
            st.error(f"Something went wrong while making the video. ({e})")

# ---------- Step 4: preview and download ----------
video_path = st.session_state.get("video_path")
if video_path and os.path.exists(video_path):
    st.success("Your video is ready.")
    st.video(video_path)
    with open(video_path, "rb") as f:
        st.download_button("Download MP4", f, file_name="my_story.mp4", mime="video/mp4")

st.divider()
st.caption("TrueStory Studio is a personal free project. Videos are AI generated and may contain inaccuracies.")
