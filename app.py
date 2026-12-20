# =====================================================
#                 BIHAR AI
#             COMPLETE AI PLATFORM
# =====================================================

import os
import re
import time
import streamlit as st

from pathlib import Path
from google import genai
from google.genai import types
from fpdf import FPDF


# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="BIHAR AI",
    page_icon="📚",
    layout="wide"
)


# =====================================================
# 2. DESIGN
# =====================================================

st.markdown("""
<style>

h1 {
    color: #1565c0;
    text-align: center;
}

h2, h3 {
    color: #1565c0;
}

.stButton button {
    width: 100%;
    border-radius: 10px;
    font-weight: bold;
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# 3. HEADER
# =====================================================

st.title("📚 BIHAR AI")

st.markdown(
    "<h4 style='text-align:center;'>"
    "Your Smart AI Learning Assistant"
    "</h4>",
    unsafe_allow_html=True
)

st.divider()


# =====================================================
# 4. API KEY
# =====================================================

def get_api_key():

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:

        try:
            api_key = st.secrets["GEMINI_API_KEY"]

        except Exception:
            api_key = None

    if not api_key:

        raise RuntimeError(
            "GEMINI_API_KEY nahi mili. "
            "Streamlit Secrets check karein."
        )

    return api_key


# =====================================================
# 5. GEMINI CLIENT
# =====================================================

@st.cache_data(ttl=3600)
def get_available_models():

    client = get_client()

    available = []

    for model in client.models.list():

        name = getattr(model, "name", None)

        if not name:
            continue

        supported = getattr(
            model,
            "supported_actions",
            None
        )

        if supported and "generateContent" not in supported:
            continue

        name = name.replace("models/", "")

        if "gemini" in name.lower():
            available.append(name)

    # Recommended model ko sabse pehle rakho
    preferred = "gemini-3.5-flash-lite"

    available.sort(
        key=lambda name: (
            name != preferred,
            "flash" not in name.lower()
        )
    )

    if not available:
        raise RuntimeError("Koi Gemini model nahi mila.")

    return available

    return genai.Client(
        api_key=get_api_key()
    )


# =====================================================
# 6. AVAILABLE MODELS
# =====================================================

@st.cache_data(ttl=3600)
def get_available_models():

    client = get_client()

    available = []

    for model in client.models.list():

        name = getattr(model, "name", None)

        if not name:
            continue

        supported = getattr(
            model,
            "supported_actions",
            None
        )

        if supported and "generateContent" not in supported:
            continue

        name = name.replace("models/", "")

        if "gemini" in name.lower():
            available.append(name)

    available.sort(
        key=lambda name: (
            "flash" not in name.lower(),
            "lite" in name.lower()
        )
    )

    if not available:

        raise RuntimeError(
            "Koi supported Gemini model nahi mila."
        )

    return available


# =====================================================
# 7. ERROR HANDLING
# =====================================================

def is_temporary_error(error):

    message = str(error).lower()

    temporary_words = [
        "429",
        "500",
        "502",
        "503",
        "504",
        "timeout",
        "unavailable",
        "resource_exhausted",
        "rate limit"
    ]

    return any(
        word in message
        for word in temporary_words
    )


# =====================================================
# 8. AI RESPONSE ENGINE
# =====================================================

def generate_ai_response(
    prompt,
    max_tokens=5000
):

    client = get_client()

    models = get_available_models()

    errors = []

    for model in models[:2]:

        try:

            response = client.models.generate_content(

                model=model,

                contents=prompt,

                config=types.GenerateContentConfig(

                    temperature=0.4,

                    max_output_tokens=max_tokens

                )

            )

            answer = response.text

            if answer and answer.strip():

                return answer.strip()

            errors.append(
                f"{model}: Empty response"
            )

        except Exception as error:

            errors.append(str(error))

          if is_temporary_error(error) or "404" in str(error):

    continue

raise  

    raise RuntimeError(
        "Gemini abhi busy hai. "
        "Thodi der baad dobara try karein."
    )


# =====================================================
# 9. NOTES GENERATOR
# =====================================================

def generate_notes(
    transcript,
    language="Hindi",
    level="Basic to Advanced"
):

    prompt = f"""
You are BIHAR AI, an expert educational teacher.

Create detailed study notes.

LANGUAGE:
{language}

LEVEL:
{level}

SOURCE CONTENT:
{transcript}

FOLLOW THIS STRUCTURE:

1. Topic Name
2. Introduction
3. Definition
4. Important Concepts
5. Detailed Explanation
6. Examples
7. Important Points
8. Advantages and Disadvantages
9. Exam Important Questions
10. Short Revision Notes
11. Practice Questions
12. Conclusion

RULES:

- Explain in simple language.
- Use headings and subheadings.
- Give examples.
- Explain difficult English words in Hindi.
- Do not invent facts.
- Make notes useful for students.
- Keep everything organized.

Prepare complete study notes.
"""

    return generate_ai_response(
        prompt,
        max_tokens=8000
    )


# =====================================================
# 10. YOUTUBE VIDEO ID
# =====================================================

def get_video_id(url):

    patterns = [

        r"(?:youtube\.com/watch\?v=)([a-zA-Z0-9_-]{11})",

        r"(?:youtu\.be/)([a-zA-Z0-9_-]{11})",

        r"(?:youtube\.com/embed/)([a-zA-Z0-9_-]{11})",

        r"(?:youtube\.com/shorts/)([a-zA-Z0-9_-]{11})"

    ]

    for pattern in patterns:

        match = re.search(pattern, url)

        if match:

            return match.group(1)

    raise ValueError(
        "Sahi YouTube video link dalein."
    )


# =====================================================
# 11. YOUTUBE TRANSCRIPT
# =====================================================

def fetch_youtube_transcript(url):

    from youtube_transcript_api import (
        YouTubeTranscriptApi
    )

    video_id = get_video_id(url)

    api = YouTubeTranscriptApi()

    transcript = api.fetch(
        video_id,
        languages=["hi", "en"]
    )

    text_content = "\n".join(
        snippet.text
        for snippet in transcript.snippets
    )

    if not text_content.strip():

        raise RuntimeError(
            "Video ka transcript nahi mila."
        )

    return text_content


# =====================================================
# 12. PDF GENERATOR
# =====================================================

def create_pdf(content):

    font_path = (
        Path(__file__).parent
        / "NotoSansDevanagari-Regular.ttf"
    )

    if not font_path.exists():

        raise FileNotFoundError(
            "Hindi font file nahi mili."
        )

    pdf = FPDF()

    pdf.set_auto_page_break(
        auto=True,
        margin=15
    )

    pdf.add_page()

    pdf.add_font(
        family="Hindi",
        fname=str(font_path)
    )

    pdf.set_text_shaping(True)

    pdf.set_font(
        "Hindi",
        size=18
    )

    pdf.multi_cell(
        w=0,
        h=12,
        text="BIHAR AI - STUDY NOTES",
        align="C"
    )

    pdf.ln(5)

    pdf.set_font(
        "Hindi",
        size=12
    )

    pdf.multi_cell(
        w=0,
        h=8,
        text=content
    )

    return bytes(pdf.output())


# =====================================================
# 13. CHATBOT ENGINE
# =====================================================

def smart_chatbot_reply(question, history):

    conversation = ""

    for chat in history[-6:]:

        role = (
            "Student"
            if chat["role"] == "user"
            else "BIHAR AI"
        )

        conversation += (
            f"\n{role}: {chat['content']}\n"
        )

    prompt = f"""
You are BIHAR AI, a helpful educational teacher.

RULES:

- Answer in simple Hindi.
- Explain difficult topics with examples.
- Give clear and correct answers.
- Keep answers organized.
- Avoid unnecessary long explanations.
- Teach students step by step.

PREVIOUS CONVERSATION:

{conversation}

LATEST QUESTION:

{question}

Answer the latest question.
"""

    return generate_ai_response(
        prompt,
        max_tokens=1500
    )


# =====================================================
# 14. SESSION STATE
# =====================================================

if "generated_notes" not in st.session_state:

    st.session_state.generated_notes = ""

if "chat_history" not in st.session_state:

    st.session_state.chat_history = []


# =====================================================
# 15. SIDEBAR
# =====================================================

st.sidebar.title("📚 BIHAR AI")

page = st.sidebar.radio(

    "Choose Service",

    [
        "AI Notes Generator",
        "YouTube Notes",
        "AI Chatbot"
    ]

)


# =====================================================
# 16. AI NOTES PAGE
# =====================================================

if page == "AI Notes Generator":

    st.header("📝 AI Notes Generator")

    topic = st.text_area(
        "Apna topic ya study material likhein",
        height=220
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
        "Study Level",
        [
            "Basic",
            "Basic to Advanced",
            "Advanced",
            "Exam Preparation"
        ]
    )

    if st.button("🚀 Generate Notes"):

        if not topic.strip():

            st.warning(
                "Pehle topic likhein."
            )

        else:

            try:

                with st.spinner(
                    "BIHAR AI notes bana raha hai..."
                ):

                    notes = generate_notes(
                        topic,
                        language,
                        level
                    )

                    st.session_state.generated_notes = notes

                st.success(
                    "Notes successfully ban gaye!"
                )

            except Exception as error:

                st.error(
                    f"Error: {error}"
                )

    if st.session_state.generated_notes:

        st.divider()

        st.subheader("📖 Your Study Notes")

        st.markdown(
            st.session_state.generated_notes
        )

        st.download_button(
            "📄 Download TXT",
            data=st.session_state.generated_notes,
            file_name="BIHAR_AI_Notes.txt",
            mime="text/plain"
        )

        try:

            pdf_data = create_pdf(
                st.session_state.generated_notes
            )

            st.download_button(
                "📕 Download Hindi PDF",
                data=pdf_data,
                file_name="BIHAR_AI_Notes.pdf",
                mime="application/pdf"
            )

        except Exception as error:

            st.warning(
                f"PDF Error: {error}"
            )


# =====================================================
# 17. YOUTUBE NOTES PAGE
# =====================================================

if page == "YouTube Notes":

    st.header("🎥 YouTube Video Notes")

    youtube_url = st.text_input(
        "YouTube Video Link"
    )

    if st.button("Generate YouTube Notes"):

        if not youtube_url.strip():

            st.warning(
                "YouTube link dalein."
            )

        else:

            try:

                with st.spinner(
                    "Transcript nikala ja raha hai..."
                ):

                    transcript = fetch_youtube_transcript(
                        youtube_url
                    )

                with st.spinner(
                    "Notes banaye ja rahe hain..."
                ):

                    notes = generate_notes(
                        transcript,
                        "Hindi",
                        "Basic to Advanced"
                    )

                    st.session_state.generated_notes = notes

                st.success(
                    "YouTube Notes ready hain!"
                )

            except Exception as error:

                st.error(
                    f"Error: {error}"
                )

    if st.session_state.generated_notes:

        st.divider()

        st.subheader("📖 YouTube Study Notes")

        st.markdown(
            st.session_state.generated_notes
        )

        st.download_button(
            "📄 Download TXT",
            data=st.session_state.generated_notes,
            file_name="YouTube_Notes.txt",
            mime="text/plain"
        )

        try:

            pdf_data = create_pdf(
                st.session_state.generated_notes
            )

            st.download_button(
                "📕 Download PDF",
                data=pdf_data,
                file_name="YouTube_Notes.pdf",
                mime="application/pdf"
            )

        except Exception as error:

            st.warning(
                f"PDF Error: {error}"
            )


# =====================================================
# 18. AI CHATBOT PAGE
# =====================================================

if page == "AI Chatbot":

    st.header("🤖 BIHAR AI Chatbot")

    st.write(
        "Apna sawal poochhein. BIHAR AI aapki madad karega."
    )

    for message in st.session_state.chat_history:

        with st.chat_message(
            message["role"]
        ):

            st.markdown(
                message["content"]
            )

    question = st.chat_input(
        "Yahan apna sawal likhein..."
    )

    if question:

        st.session_state.chat_history.append({

            "role": "user",

            "content": question

        })

        with st.chat_message("user"):

            st.markdown(question)

        with st.chat_message("assistant"):

            try:

                with st.spinner(
                    "BIHAR AI jawab taiyar kar raha hai..."
                ):

                    answer = smart_chatbot_reply(
                        question,
                        st.session_state.chat_history[:-1]
                    )

                st.markdown(answer)

                st.session_state.chat_history.append({

                    "role": "assistant",

                    "content": answer

                })

            except Exception as error:

                st.error(
                    f"Chatbot Error: {error}"
                )

    if st.button("🗑️ Clear Chat"):

        st.session_state.chat_history = []

        st.rerun()


# =====================================================
# 19. FOOTER
# =====================================================

st.divider()

st.markdown(
    """
    <div style='text-align:center;'>
        <h4>🚀 BIHAR AI</h4>
        <p>Your Smart AI Learning Assistant</p>
        <p>Made with Python and Streamlit</p>
    </div>
    """,
    unsafe_allow_html=True
)
