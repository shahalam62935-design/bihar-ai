import streamlit as st
import re
from youtube_transcript_api import YouTubeTranscriptApi
from google import genai

st.set_page_config(
    page_title="BIHAR AI",
    page_icon="📚"
)

st.title("🚀 BIHAR AI")
st.subheader("Your Smart AI Teacher")

# Gemini API connection
try:
    api_key = st.secrets["GEMINI_API_KEY"]
    client = genai.Client(api_key=api_key)
except Exception:
    client = None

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

    elif client is None:
        st.error("Gemini API connection nahi hua.")

    else:
        try:
            with st.spinner("Transcript mil rahi hai..."):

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
                height=200
            )

            with st.spinner("Gemini AI notes bana raha hai..."):

                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=(
                        "Is YouTube transcript ko simple Hindi mein "
                        "achhe study notes mein badlo. "
                        "Heading, important points aur summary do.\n\n"
                        + text[:30000]
                    )
                )

            st.write("## 📝 AI Hindi Notes")
            st.markdown(response.text)

        except Exception as e:
            st.error("Error: " + str(e))
