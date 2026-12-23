import streamlit as st
import os
import time
import tempfile
from pathlib import Path
from google import genai
from fpdf import FPDF

# =====================================
# BIHAR AI ASSISTANT 3.0
# =====================================

st.set_page_config(
    page_title="BIHAR AI",
    page_icon="🤖",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent
FONT_PATH = BASE_DIR / "fonts" / "NotoSansDevanagari-Regular.ttf"

# =====================================
# GEMINI API
# =====================================

try:
    API_KEY = st.secrets["GEMINI_API_KEY"]
    client = genai.Client(api_key=API_KEY)
    MODEL = "gemini-3.5-flash-lite"

except Exception as e:
    st.error("Gemini API Error: " + str(e))
    st.stop()

# =====================================
# SESSION STATE
# =====================================

if "messages" not in st.session_state:
    st.session_state.messages = []

# =====================================
# PREMIUM DARK DESIGN
# =====================================

st.markdown("""
<style>

/* ERROR MESSAGE DARK BACKGROUND */

[data-testid="stAlert"] {
    background: #171717 !important;
    border: 1px solid #444444 !important;
}

[data-testid="stAlert"] div,
[data-testid="stAlert"] p,
[data-testid="stAlert"] span {
    background: transparent !important;
    color: #ffffff !important;
    opacity: 1 !important;
}
/* AI ANSWER DARK BOX */

[data-testid="stChatMessage"] {
    background-color: #212121 !important;
    border: 1px solid #383838 !important;
    border-radius: 14px !important;
    padding: 15px !important;
}

[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] li {
    color: #ffffff !important;
}
/* ATTACH FILE DARK DESIGN */

[data-testid="stFileUploader"] {
    background: #303030 !important;
    border: 1px solid #444 !important;
    border-radius: 14px !important;
    padding: 12px !important;
}

[data-testid="stFileUploader"] section {
    background: #303030 !important;
    border: none !important;
}

[data-testid="stFileUploader"] label,
[data-testid="stFileUploader"] small,
[data-testid="stFileUploader"] span,
[data-testid="stFileUploader"] p {
    color: #ffffff !important;
}

[data-testid="stFileUploader"] button {
    background: #444444 !important;
    color: #ffffff !important;
    border: 1px solid #666 !important;
    border-radius: 8px !important;
}
.stApp {
    background: #212121 !important;
    color: white !important;
}

.block-container {
    max-width: 900px;
    padding-top: 2rem;
    padding-bottom: 4rem;
}

.main-title {
    text-align: center;
    font-size: 38px;
    font-weight: 800;
    color: white;
}

.subtitle {
    text-align: center;
    color: #AAAAAA;
}

.stApp p,
.stApp label,
.stApp h1,
.stApp h2,
.stApp h3 {
    color: white !important;
}

[data-testid="stTextArea"] textarea {
    background: #303030 !important;
    color: white !important;
    -webkit-text-fill-color: white !important;
    border: 1px solid #555 !important;
    border-radius: 15px !important;
}

[data-testid="stFileUploader"] {
    background: #252525 !important;
    border: 1px solid #3B82F6 !important;
    border-radius: 15px !important;
    padding: 12px !important;
}

[data-testid="stFileUploader"] * {
    color: white !important;
}

[data-testid="stChatMessage"] {
    background: #303030 !important;
    border: 1px solid #444 !important;
    border-radius: 16px !important;
    padding: 16px !important;
}

[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] li {
    color: white !important;
    line-height: 1.8 !important;
}

[data-testid="stForm"] {
    background: #262626 !important;
    border: 1px solid #444 !important;
    border-radius: 18px !important;
    padding: 15px !important;
}

[data-testid="stFormSubmitButton"] button {
    background: linear-gradient(
        90deg,
        #2563EB,
        #0EA5E9
    ) !important;

    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    min-height: 48px !important;
    font-weight: bold !important;
}

[data-testid="stDownloadButton"] button {
    background: linear-gradient(
        90deg,
        #1565FF,
        #00A8E8
    ) !important;

    color: white !important;
    border: 2px solid #38BDF8 !important;
    border-radius: 12px !important;
    min-height: 48px !important;
    width: 100% !important;
}

[data-testid="stDownloadButton"] button p {
    color: white !important;
    font-weight: bold !important;
}

[data-testid="stSidebar"] {
    background: #171717 !important;
}

[data-testid="stSidebar"] * {
    color: white !important;
}

hr {
    border-color: #444 !important;
}

</style>
""", unsafe_allow_html=True)

# =====================================
# HEADER
# =====================================

st.markdown(
    '<div class="main-title">🤖 BIHAR AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Your Personal AI Assistant</div>',
    unsafe_allow_html=True
)

st.divider()

# =====================================
# SIDEBAR
# =====================================

with st.sidebar:

    st.title("🤖 BIHAR AI")
    st.caption("Your Smart AI Assistant")

    if st.button("➕ New Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.divider()

    st.subheader("Features")

    st.write("💬 AI Chat")
    st.write("📄 PDF Analysis")
    st.write("🖼️ Image Understanding")
    st.write("🎥 Video Analysis")
    st.write("🎵 Audio Analysis")
    st.write("💻 Coding Assistant")
    st.write("🌐 Language Assistant")

    st.divider()

    st.caption("BIHAR AI Version 3.0")

# =====================================
# AI FUNCTION
# =====================================

def ask_bihar_ai(prompt, files):

    contents = []

    system_prompt = """
    You are BIHAR AI, an intelligent AI assistant.

    Rules:
    1. Support Hindi and English.
    2. Understand user instructions.
    3. Explain difficult topics simply.
    4. Analyze uploaded files carefully.
    5. Never invent information from files.
    6. Help with education, coding and writing.
    7. Give clear and organized answers.
    """

    contents.append(system_prompt)
    contents.append("USER QUESTION:\n" + prompt)

    temp_paths = []
    remote_files = []

    try:

        for uploaded in files:

            suffix = Path(uploaded.name).suffix.lower()

            if suffix == ".txt":

                text_content = uploaded.getvalue().decode(
                    "utf-8",
                    errors="replace"
                )

                contents.append(
                    f"FILE: {uploaded.name}\n{text_content}"
                )

            elif suffix == ".csv":

                import pandas as pd
                import io

                df = pd.read_csv(
                    io.BytesIO(uploaded.getvalue())
                )

                contents.append(
                    f"FILE: {uploaded.name}\n{df.to_string()}"
                )

            else:

                with tempfile.NamedTemporaryFile(
                    delete=False,
                    suffix=suffix
                ) as temp:

                    temp.write(uploaded.getvalue())
                    temp_path = temp.name

                temp_paths.append(temp_path)

                remote_file = client.files.upload(
                    file=temp_path
                )

                remote_files.append(remote_file)

                while (
                    remote_file.state
                    and remote_file.state.name == "PROCESSING"
                ):

                    time.sleep(3)

                    remote_file = client.files.get(
                        name=remote_file.name
                    )

                if (
                    remote_file.state
                    and remote_file.state.name == "FAILED"
                ):

                    raise Exception(
                        uploaded.name + " प्रोसेस नहीं हो सकी।"
                    )

                contents.append(remote_file)

        response = client.models.generate_content(
            model=MODEL,
            contents=contents
        )

        return response.text or "अभी जवाब उपलब्ध नहीं है।"

    finally:

        for remote_file in remote_files:

            try:
                client.files.delete(
                    name=remote_file.name
                )
            except Exception:
                pass

        for path in temp_paths:

            try:
                os.remove(path)
            except OSError:
                pass

BASE_DIR = Path(__file__).resolve().parent

FONT_PATH = (
    BASE_DIR
    / "fonts"
    / "NotoSansDevanagari-Regular.ttf"
)
# =====================================
# PDF GENERATOR
# =====================================

def create_pdf(text):

    if not FONT_PATH.exists():

        raise FileNotFoundError(
            "Hindi font नहीं मिली। "
            "fonts folder चेक करें।"
        )

    pdf = FPDF()

    pdf.set_auto_page_break(
        auto=True,
        margin=15
    )

    pdf.add_page()

    pdf.add_font(
        "Hindi",
        fname=str(FONT_PATH)
    )

    pdf.set_title("BIHAR AI Answer")

    pdf.set_font(
        "Hindi",
        size=20
    )

    pdf.cell(
        w=0,
        h=15,
        text="BIHAR AI",
        align="C"
    )

    pdf.ln(15)

    pdf.set_font(
        "Hindi",
        size=12
    )

    pdf.multi_cell(
        w=0,
        h=8,
        text=str(text)
    )

    return bytes(pdf.output())

# =====================================
# CHAT HISTORY + PDF BUTTON
# =====================================

for index, message in enumerate(
    st.session_state.messages
):

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message["role"] == "assistant":

            try:

                pdf_data = create_pdf(
                    message["content"]
                )

                st.download_button(
                    label="📥 Download PDF",
                    data=pdf_data,
                    file_name=f"BIHAR_AI_Answer_{index}.pdf",
                    mime="application/pdf",
                    key=f"pdf_download_{index}",
                    use_container_width=True
                )

            except Exception as e:

                st.error(
                    "PDF Error: " + str(e)
                )

# =====================================
# MESSAGE BOX
# =====================================

st.markdown("### 💬 Ask BIHAR AI")

st.caption(
    "अपना सवाल लिखें या फाइल अपलोड करें।"
)

with st.form("bihar_ai_message_form"):

    prompt = st.text_area(
        "Message",
        placeholder="BIHAR AI से कुछ भी पूछें...",
        height=130,
        label_visibility="collapsed"
    )

    uploaded_files = st.file_uploader(
        "📎 Attach Files",
        type=[
            "pdf", "png", "jpg", "jpeg",
            "webp", "mp3", "wav", "m4a",
            "mp4", "mov", "txt", "csv"
        ],
        accept_multiple_files=True
    )

    send_button = st.form_submit_button(
        "🚀 Send to BIHAR AI",
        use_container_width=True
    )

# =====================================
# SEND MESSAGE
# =====================================

if send_button:

    if "user_prompt" not in st.session_state:
    st.session_state.user_prompt = ""

user_text = st.text_input(
    "अपना सवाल लिखें",
    key="user_prompt"
)

if st.button("Send"):
    if user_text.strip():
        prompt = user_text.strip()
        st.session_state.user_prompt = ""
        st.rerun()
    if not prompt.strip() and not uploaded_files:

        st.warning(
            "पहले सवाल लिखें या फाइल अपलोड करें।"
        )

    else:

        user_text = prompt.strip()

        if not user_text:
            user_text = "अपलोड की गई फाइलों का विश्लेषण करो।"

        st.session_state.messages.append({
            "role": "user",
            "content": user_text
        })

        with st.chat_message("user"):
            st.markdown(user_text)

            for file in uploaded_files:
                st.caption("📎 " + file.name)

        with st.chat_message("assistant"):

            with st.spinner("🤖 BIHAR AI सोच रहा है..."):

                try:

                    answer = ask_bihar_ai(
                        user_text,
                        uploaded_files or []
                    )

                    if not answer or not answer.strip():
                        answer = "माफ कीजिए, जवाब नहीं मिल पाया।"

                    st.markdown(answer)

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer
                    })

                except Exception as e:

                    st.error(
                        "AI Error: " + str(e)
                    )

        st.rerun()

# =====================================
# FOOTER
# =====================================

st.divider()

st.caption(
    "© 2026 BIHAR AI | Powered by Artificial Intelligence"
)
