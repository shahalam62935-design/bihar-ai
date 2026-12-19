import streamlit as st
import re
from youtube_transcript_api import YouTubeTranscriptApi

st.set_page_config(
    page_title="BIHAR AI",
    page_icon="📚"
)

st.title("🚀 BIHAR AI")
st.subheader("Your Smart AI Teacher")

st.write("### 📚 YouTube Video se Hindi Notes")

video_link = st.text_input("Paste YouTube Video Link")

def get_video_id(url):
    match = re.search(
        r"(?:v=|youtu\.be/|shorts/)([a-zA-Z0-9_-]{11})",
        url
    )
    return match.group(1) if match else None

if st.button("Get Video Transcript"):
    video_id = get_video_id(video_link)

    if not video_id:
        st.error("Please enter a valid YouTube link.")

    else:
        try:
            with st.spinner("Video ki transcript mil rahi hai..."):
                transcript = YouTubeTranscriptApi().fetch(
                    video_id,
                    languages=["hi", "en"]
                )

                text = " ".join(
                    snippet.text for snippet in transcript
                )

            st.success("Transcript successfully mil gayi!")
            st.text_area(
                "Video Transcript",
                text,
                height=300
            )

        except Exception:
            st.error(
                "Transcript nahi mili. Is video mein captions "
                "available nahi ho sakte."
            )
