import os
import re
import time
import random
import streamlit as st

from pathlib import Path
from google import genai
from google.genai import types
from fpdf import FPDF

# ==========================================
# BIHAR AI VERSION 1.0
# ==========================================

st.set_page_config(
    page_title="BIHAR AI",
    page_icon="📚",
    layout="wide"
)

# ==========================================
# DESIGN
# ==========================================

st.markdown("""
<style>

.stApp {
    background: #f5f8ff;
}

.main-title {
    text-align: center;
    color: #1455a0;
    font-size: 42px;
    font-weight: bold;
}

.sub-title {
    text-align: center;
    color: #555;
    font-size: 18px;
}

div.stButton > button {
    width: 100%;
    border-radius: 10px;
    height: 48px;
    background-color: #1455a0;
    color: white;
    font-weight: bold;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# HEADER
# ==========================================

st.markdown(
    '<div class="main-title">📚 BIHAR AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">'
    'Your Smart AI Learning Assistant'
    '</div>',
    unsafe_allow_html=True
)

st.divider()


# ==========================================
# API KEY
# ==========================================

def get_api_key():

    key = os.getenv("GEMINI_API_KEY")

    try:
        key = st.secrets.get(
            "GEMINI_API_KEY",
            key
        )
    except Exception:
        pass

    if not key:
        raise ValueError(
            "GEMINI_API_KEY missing. "
            "Streamlit Secrets check karein."
        )

    return key


# ==========================================
# GEMINI CLIENT
# ==========================================

@st.cache_resource
def get_client():

    return genai.Client(
        api_key=get_api_key()
    )


# ==========================================
# AVAILABLE MODEL DETECTION
# ==========================================

def get_available_models():

    client = get_client()

    available = []

    for model in client.models.list():

        name = getattr(model, "name", "")

        actions = getattr(
            model,
            "supported_actions",
            []
        ) or []

        if not name:
            continue

        model_name = name.replace(
            "models/",
            ""
        )

        if (
            "gemini" in model_name.lower()
            and (
                not actions
                or "generateContent" in actions
            )
        ):
            available.append(model_name)

    priority = [
        "gemini-3.8-flash",
        "gemini-3.5-flash-lite",
        "gemini-flash-latest",
        "gemini-3.1-flash-lite"
    ]

    ordered = [
        name for name in priority
        if name in available
    ]

    ordered += [
        name for name in available
        if name not in ordered
    ]

    return ordered


# ==========================================
# ERROR DETECTION
# ==========================================

def temporary_error(error):

    message = str(error).lower()

    codes = [
        "429",
        "500",
        "502",
        "503",
        "504",
        "unavailable",
        "resource_exhausted",
        "timeout",
        "rate limit"
    ]

    return any(
        code in message
        for code in codes
    )


# ==========================================
# AI NOTES GENERATOR
# ==========================================

def generate_notes(
    transcript,
    language="Hindi",
    level="Competitive Exam"
):

    if not transcript.strip():

        raise ValueError(
            "Transcript khali hai."
        )

    if len(transcript) > 100000:

        raise ValueError(
            "Transcript bahut lamba hai. "
            "Chhote parts mein paste karein."
        )

    client = get_client()

    prompt = f"""
You are BIHAR AI, an expert educational teacher.

Create detailed, accurate and high-quality
educational notes from the transcript.

LANGUAGE: {language}

LEVEL: {level}

FOLLOW THIS STRUCTURE:

1. Chapter Introduction
2. Learning Objectives
3. Detailed Explanation
4. Important Definitions
5. Important Facts
6. Examples
7. Important Points
8. Short Questions and Answers
9. 15 MCQ Questions
10. MCQ Answer Key
11. Quick Revision
12. Chapter Summary

SPECIAL RULES:

- Explain every topic clearly.
- Use simple Hindi.
- Include important English terms.
- Explain difficult words.
- Do not invent historical facts.
- Avoid repeated information.
- Make notes useful for examinations.
- Keep the output well organized.
- Give correct answers to MCQs.

TRANSCRIPT:

{transcript}
"""

    models = get_available_models()

    if not models:

        raise RuntimeError(
            "API Key ke liye koi suitable Gemini "
            "model available nahi mila."
        )

    errors = []

    for model in models[:3]:

        for attempt in range(2):

            try:

                response = client.models.generate_content(

                    model=model,

                    contents=prompt,

                    config=types.GenerateContentConfig(

                        temperature=0.3,

                        max_output_tokens=12000
                    )
                )

                result = response.text

                if result and result.strip():

                    return result

                raise ValueError(
                    "AI response empty hai."
                )

            except Exception as error:

                errors.append(
                    f"{model}: {str(error)}"
                )

                if temporary_error(error):

                    if attempt == 0:

                        time.sleep(
                            5 * (2 ** attempt)
                            + random.randint(0, 2)
                        )

                        continue

                    break

                if "404" in str(error):
                    break

                if "400" in str(error):
                    raise RuntimeError(
                        "Request galat hai: "
                        + str(error)
                    )

                if "403" in str(error):
                    raise RuntimeError(
                        "API permission denied. "
                        "API Key check karein."
                    )

                raise RuntimeError(str(error))

    raise RuntimeError(
        "Gemini ke available models abhi "
        "response nahi de rahe hain.\n\n"
        + "\n".join(errors[-3:])
    )


# ==========================================
# YOUTUBE TRANSCRIPT
# ==========================================

def get_video_id(url):

    patterns = [
        r"(?:v=|/)([A-Za-z0-9_-]{11})",
        r"youtu\.be/([A-Za-z0-9_-]{11})"
    ]

    for pattern in patterns:

        match = re.search(pattern, url)

        if match:
            return match.group(1)

    return None


def fetch_youtube_transcript(url):

    from youtube_transcript_api import (
        YouTubeTranscriptApi
    )

    video_id = get_video_id(url)

    if not video_id:

        raise ValueError(
            "Valid YouTube URL paste karein."
        )

    api = YouTubeTranscriptApi()

    transcript = api.fetch(
        video_id,
        languages=["hi", "en"]
    )

    return "\n".join(
        item.text for item in transcript
    )


# ==========================================
# HINDI PDF GENERATOR
# ==========================================

def create_pdf(notes):

    font_path = (
        Path(__file__).parent
        / "NotoSansDevanagari-Regular.ttf"
    )

    if not font_path.exists():

        raise FileNotFoundError(
            "Hindi Font file nahi mili."
        )

    pdf = FPDF()

    pdf.add_page()

    pdf.set_auto_page_break(
        auto=True,
        margin=15
    )

    pdf.add_font(
        "Hindi",
        fname=str(font_path)
    )

    pdf.set_text_shaping(
        use_shaping_engine=True
    )

    pdf.set_font(
        "Hindi",
        size=18
    )

    pdf.multi_cell(
        0,
        12,
        "BIHAR AI - STUDY NOTES",
        align="C"
    )

    pdf.ln(8)

    pdf.set_font(
        "Hindi",
        size=12
    )

    pdf.multi_cell(
        0,
        9,
        notes
    )

    return bytes(pdf.output())


# ==========================================
# USER INPUT
# ==========================================

st.subheader("🎓 AI Study Notes Generator")

video_title = st.text_input(
    "Video / Chapter Name",
    placeholder="Bihar History"
)

youtube_url = st.text_input(
    "YouTube Video Link",
    placeholder="YouTube URL paste karein"
)

if st.button("Get YouTube Transcript"):

    if not youtube_url.strip():

        st.warning(
            "Pehle YouTube URL paste karein."
        )

    else:

        try:

            with st.spinner(
                "Transcript download ho raha hai..."
            ):

                transcript_text = (
                    fetch_youtube_transcript(
                        youtube_url
                    )
                )

                st.session_state[
                    "transcript"
                ] = transcript_text

            st.success(
                "Transcript successfully mil gaya!"
            )

        except Exception as error:

            st.error(
                f"Transcript Error: {error}"
            )


transcript = st.text_area(

    "Video Transcript",

    value=st.session_state.get(
        "transcript",
        ""
    ),

    height=250,

    placeholder="Yahan transcript paste karein..."
)


language = st.selectbox(
    "Notes Language",
    [
        "Hindi",
        "English",
        "Hindi + English"
    ]
)

level = st.selectbox(
    "Education Level",
    [
        "Basic",
        "School Level",
        "Competitive Exam",
        "Advanced"
    ]
)


# ==========================================
# GENERATE NOTES
# ==========================================

if st.button("🚀 Generate AI Notes"):

    if not transcript.strip():

        st.warning(
            "Pehle transcript paste karein."
        )

    else:

        try:

            with st.spinner(
                "BIHAR AI aapke notes bana raha hai..."
            ):

                notes = generate_notes(
                    transcript,
                    language,
                    level
                )

                st.session_state[
                    "notes"
                ] = notes

            st.success(
                "AI Notes Successfully Generated!"
            )

        except Exception as error:

            st.error(
                f"Notes Error: {error}"
            )


# ==========================================
# DISPLAY NOTES
# ==========================================

if st.session_state.get("notes"):

    st.divider()

    st.subheader("📖 Generated Study Notes")

    st.markdown(
        st.session_state["notes"]
    )

    st.download_button(

        label="📥 Download TXT Notes",

        data=st.session_state["notes"],

        file_name="BIHAR_AI_Notes.txt",

        mime="text/plain"
    )

    # ======================================
    # PDF DOWNLOAD
    # ======================================

    try:

        pdf_data = create_pdf(
            st.session_state["notes"]
        )

        st.download_button(

            label="📚 Download Hindi PDF",

            data=pdf_data,

            file_name="BIHAR_AI_Notes.pdf",

            mime="application/pdf"
        )

    except Exception as error:

        st.warning(
            f"PDF abhi ready nahi hai: {error}"
        )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.markdown(
    """
    <center>
    <h4>BIHAR AI</h4>
    Your Smart AI Learning Assistant
    <br>
    Made with ❤️
    </center>
    """,
    unsafe_allow_html=True
)
# ==========================================
# BIHAR AI - SMART CHATBOT V2
# ==========================================

def smart_chatbot_reply(question, history):

    client = get_client()

    models = get_available_models()

    if not models:
        raise RuntimeError("Koi Gemini model available nahi hai.")

    conversation = ""

    for chat in history[-10:]:
        role = "Student" if chat["role"] == "user" else "BIHAR AI"
        conversation += f"\n{role}: {chat['content']}\n"

    prompt = f"""
You are BIHAR AI, an expert educational assistant.

Answer in simple Hindi or the language used by the student.
Explain difficult topics with examples.
Give accurate, clear and helpful answers.

Previous conversation:
{conversation}

Latest question:
{question}
"""

    errors = []

    # Try up to 3 available models
    for model in models[:3]:

        # Retry temporary server errors
        for attempt in range(2):

            try:

                response = client.models.generate_content(
                    model=model,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        temperature=0.4,
                        max_output_tokens=3000
                    )
                )

                answer = response.text

                if answer and answer.strip():
                    return answer

                raise ValueError("AI response empty hai.")

            except Exception as error:

                message = str(error).lower()

                errors.append(f"{model}: {error}")

                temporary = any(code in message for code in [
                    "503", "429", "500", "502", "504",
                    "unavailable", "resource_exhausted",
                    "timeout"
                ])

                if temporary and attempt == 0:
                    time.sleep(2)
                    continue

                if temporary:
                    break

                if "404" in message:
                    break

                raise

    raise RuntimeError(
        "Gemini ke sabhi try kiye gaye models abhi busy hain. "
        "Kuch der baad dobara koshish karein.\n"
        + "\n".join(errors[-3:])
    )


# CHAT INTERFACE

st.divider()
st.header("🤖 BIHAR AI Chatbot")

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

for chat in st.session_state.chat_history:
    with st.chat_message(chat["role"]):
        st.markdown(chat["content"])

user_question = st.chat_input("Apna sawal likhein...")

if user_question:

    st.session_state.chat_history.append({
        "role": "user",
        "content": user_question
    })

    with st.chat_message("user"):
        st.markdown(user_question)

    with st.chat_message("assistant"):

        with st.spinner("BIHAR AI jawab taiyar kar raha hai..."):

            try:

                answer = smart_chatbot_reply(
                    user_question,
                    st.session_state.chat_history[:-1]
                )

                st.markdown(answer)

                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": answer
                })

            except Exception as error:

                st.error(f"Chatbot Error: {error}")

st.divider()

if st.button("🗑️ Clear Chat"):
    st.session_state.chat_history = []
    st.rerun()
