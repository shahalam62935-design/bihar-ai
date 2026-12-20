import streamlit as st
from google import genai
from fpdf import FPDF
from pathlib import Path
import os

# -----------------------------
# BIHAR AI CONFIGURATION
# -----------------------------

st.set_page_config(
    page_title="BIHAR AI",
    page_icon="📚",
    layout="centered"
)

# -----------------------------
# DESIGN
# -----------------------------

st.markdown("""
<style>
.stApp {
    background-color: #ffffff;
}

h1 {
    color: #1565C0;
    text-align: center;
}

.subtitle {
    text-align: center;
    color: #555555;
}

.stButton>button {
    width: 100%;
    background-color: #1565C0;
    color: white;
    border-radius: 10px;
    height: 50px;
    font-size: 18px;
}
</style>
""", unsafe_allow_html=True)

# -----------------------------
# HEADER
# -----------------------------

st.title("📚 BIHAR AI")

st.markdown(
    '<p class="subtitle">Your Smart AI Learning Assistant</p>',
    unsafe_allow_html=True
)

st.divider()

st.subheader("🎓 AI Study Notes Generator")

st.write(
    "YouTube video ke transcript se Hindi mein "
    "aasaan aur detailed notes banayein."
)

# -----------------------------
# API CONNECTION
# -----------------------------

def get_gemini_client():

    api_key = st.secrets.get(
        "GEMINI_API_KEY",
        os.getenv("GEMINI_API_KEY")
    )

    if not api_key:
        raise ValueError(
            "Gemini API Key nahi mili. "
            "Streamlit Secrets check karein."
        )

    return genai.Client(api_key=api_key)


# -----------------------------
# NOTES GENERATOR
# -----------------------------

def generate_notes(transcript):

    client = get_gemini_client()

    prompt = f"""
    Tum BIHAR AI ke expert teacher ho.

    Neeche diye gaye transcript se
    detailed educational notes banao.

    Rules:

    1. Notes Hindi mein banao.
    2. Language bahut aasaan rakho.
    3. Important English terms bhi likho.
    4. Har topic ko examples ke saath samjhao.
    5. Important points alag dikhao.
    6. Short questions aur answers banao.
    7. MCQ questions banao.
    8. Notes ko headings mein divide karo.
    9. Koi bhi important information mat chhodo.

    Transcript:

    {transcript}
    """

    response = client.models.generate_content(
        model="gemini-3.8-flash",
        contents=prompt
    )

    if not response.text:
        raise ValueError("AI se notes generate nahi hue.")

    return response.text


# -----------------------------
# PDF GENERATOR
# -----------------------------

def create_pdf(notes):

    pdf = FPDF()

    pdf.add_page()

    pdf.set_auto_page_break(
        auto=True,
        margin=15
    )

    font_path = Path(__file__).parent / (
        "NotoSansDevanagari-Regular.ttf"
    )

    if not font_path.exists():
        raise FileNotFoundError(
            "Hindi Font File nahi mili."
        )

    pdf.add_font(
        "Hindi",
        fname=str(font_path)
    )

    # Hindi text shaping
    pdf.set_text_shaping(
        use_shaping_engine=True
    )

    pdf.set_font(
        "Hindi",
        size=18
    )

    pdf.cell(
        0,
        15,
        "BIHAR AI - STUDY NOTES",
        align="C"
    )

    pdf.ln(15)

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


# -----------------------------
# USER INPUT
# -----------------------------

video_title = st.text_input(
    "📌 Video ka naam",
    placeholder="Video ka title likhein"
)

youtube_link = st.text_input(
    "🔗 YouTube Video Link",
    placeholder="YouTube URL paste karein"
)

transcript = st.text_area(
    "📝 Video Transcript",
    placeholder="Yahan video ka transcript paste karein...",
    height=250
)

st.caption(
    "Note: YouTube link dene se transcript automatically "
    "download nahi hoga. Transcript yahan paste karein."
)

# -----------------------------
# GENERATE BUTTON
# -----------------------------

if st.button("🚀 Generate AI Notes"):

    if not transcript.strip():

        st.warning(
            "Pehle video ka transcript paste karein."
        )

    else:

        try:

            with st.spinner(
                "BIHAR AI aapke notes bana raha hai..."
            ):

                notes = generate_notes(transcript)

                st.session_state["notes"] = notes

                st.session_state["title"] = video_title

            st.success(
                "AI Notes Successfully Generated!"
            )

        except Exception as e:

            st.error(
                f"Notes Error: {str(e)}"
            )


# -----------------------------
# DISPLAY NOTES
# -----------------------------

if "notes" in st.session_state:

    st.divider()

    st.subheader("📖 Your AI Notes")

    st.markdown(
        st.session_state["notes"]
    )

    # -------------------------
    # DOWNLOAD PDF
    # -------------------------

    try:

        pdf_data = create_pdf(
            st.session_state["notes"]
        )

        st.download_button(
            label="📥 Download Hindi PDF",
            data=pdf_data,
            file_name="BIHAR_AI_Notes.pdf",
            mime="application/pdf"
        )

    except Exception as e:

        st.error(
            f"PDF Error: {str(e)}"
        )


# -----------------------------
# FOOTER
# -----------------------------

st.divider()

st.markdown(
    "<center>Made with ❤️ by BIHAR AI</center>",
    unsafe_allow_html=True
)
