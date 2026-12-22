import streamlit as st
import os
import time
import tempfile
from pathlib import Path
from google import genai
from fpdf import FPDF

# =====================================
# BIHAR AI ASSISTANT 2.0
# =====================================

st.set_page_config(
    page_title="BIHAR AI ASSISTANT",
    page_icon="🤖",
    layout="wide"
)

# =====================================
# GEMINI API
# =====================================

try:
    API_KEY = st.secrets["GEMINI_API_KEY"]
    client = genai.Client(api_key=API_KEY)
    MODEL = "gemini-3.5-flash-lite"

except Exception:
    st.error("Gemini API Key नहीं मिली। Streamlit Secrets चेक करें।")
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

/* MAIN BACKGROUND */

.stApp {
    background: #212121 !important;
    color: #FFFFFF !important;
}

/* MAIN WIDTH */

.block-container {
    max-width: 900px;
    padding-top: 2rem;
    padding-bottom: 4rem;
}

/* HEADER */

.main-title {
    text-align: center;
    font-size: 38px;
    font-weight: 800;
    color: #FFFFFF;
    letter-spacing: 1px;
}

.subtitle {
    text-align: center;
    color: #AAAAAA;
    font-size: 15px;
}

/* TEXT */

.stApp p,
.stApp label,
.stApp h1,
.stApp h2,
.stApp h3 {
    color: #FFFFFF !important;
}

/* MESSAGE BOX */

[data-testid="stTextArea"] textarea {
    background: #303030 !important;
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    border: 1px solid #555555 !important;
    border-radius: 18px !important;
    padding: 16px !important;
    font-size: 17px !important;
    caret-color: #FFFFFF !important;
}

[data-testid="stTextArea"] textarea:focus {
    border: 1px solid #38BDF8 !important;
    box-shadow: 0 0 0 1px #38BDF8 !important;
}

[data-testid="stTextArea"] textarea::placeholder {
    color: #AAAAAA !important;
    -webkit-text-fill-color: #AAAAAA !important;
}

/* FILE UPLOADER */

[data-testid="stFileUploader"] {
    background: #303030 !important;
    border: 1px solid #555555 !important;
    border-radius: 16px !important;
    padding: 14px !important;
}

[data-testid="stFileUploader"] * {
    color: #FFFFFF !important;
}

/* CHAT BOX */

[data-testid="stChatMessage"] {
    background: #303030 !important;
    border: 1px solid #444444 !important;
    border-radius: 18px !important;
    padding: 18px !important;
    margin-bottom: 15px !important;
}

/* CHAT TEXT */

[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] li {
    color: #FFFFFF !important;
    font-size: 16px !important;
    line-height: 1.8 !important;
}

/* CHAT HEADINGS */

[data-testid="stChatMessage"] h1,
[data-testid="stChatMessage"] h2,
[data-testid="stChatMessage"] h3 {
    color: #38BDF8 !important;
}

/* CODE */

[data-testid="stChatMessage"] pre {
    background: #111827 !important;
    border-radius: 12px !important;
    padding: 15px !important;
}

/* BUTTON */

/* =================================
   PREMIUM ATTACH FILE DESIGN
================================= */

[data-testid="stFileUploader"] {
    background: #252525 !important;
    border: 1px solid #3B82F6 !important;
    border-radius: 18px !important;
    padding: 15px !important;
    transition: 0.3s ease !important;
}

[data-testid="stFileUploader"]:hover {
    border-color: #38BDF8 !important;
    box-shadow: 0 0 12px rgba(56,189,248,0.20) !important;
}

/* BROWSE FILE BUTTON */

[data-testid="stFileUploader"] button {
    background: #303030 !important;
    color: #FFFFFF !important;
    border: 1px solid #38BDF8 !important;
    border-radius: 12px !important;
    font-weight: 700 !important;
    padding: 9px 18px !important;
}

[data-testid="stFileUploader"] button:hover {
    background: #2563EB !important;
    color: #FFFFFF !important;
}

/* =================================
   PREMIUM SEND BUTTON
================================= */

[data-testid="stFormSubmitButton"] button {
    background: linear-gradient(
        135deg,
        #2563EB,
        #0EA5E9
    ) !important;

    color: #FFFFFF !important;
    border: none !important;
    border-radius: 15px !important;
    min-height: 50px !important;
    font-size: 17px !important;
    font-weight: 800 !important;

    box-shadow: 0 4px 15px rgba(37,99,235,0.30) !important;

    transition: all 0.25s ease !important;
}

[data-testid="stFormSubmitButton"] button p {
    color: #FFFFFF !important;
    font-weight: 800 !important;
}

[data-testid="stFormSubmitButton"] button:hover {
    background: linear-gradient(
        135deg,
        #0EA5E9,
        #38BDF8
    ) !important;

    box-shadow: 0 0 20px rgba(56,189,248,0.40) !important;
    transform: translateY(-2px);
}

[data-testid="stFormSubmitButton"] button:active {
    transform: scale(0.98);
}

/* FORM CARD */

[data-testid="stForm"] {
    background: #262626 !important;
    border: 1px solid #444444 !important;
    border-radius: 22px !important;
    padding: 18px !important;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background: #171717 !important;
}

[data-testid="stSidebar"] * {
    color: #FFFFFF !important;
}

/* DIVIDER */

hr {
    border-color: #444444 !important;
}

/* FORCE PDF BUTTON DESIGN */

[data-testid="stDownloadButton"] button,
[data-testid="stDownloadButton"] button[kind] {
    background-color: #1565FF !important;
    background-image: linear-gradient(90deg, #1565FF, #00A8E8) !important;
    color: white !important;
    border: 2px solid #38BDF8 !important;
    border-radius: 12px !important;
    min-height: 48px !important;
    width: 100% !important;
    opacity: 1 !important;
}

[data-testid="stDownloadButton"] button p,
[data-testid="stDownloadButton"] button span {
    color: white !important;
    font-weight: 800 !important;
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

    st.caption("BIHAR AI Version 2.0")

# =====================================
# AI PROCESSING FUNCTION
# =====================================

def ask_bihar_ai(prompt, files):

    contents = []

    system_prompt = """
    You are BIHAR AI, an intelligent personal AI assistant.

    Rules:

    1. Understand the user's instructions.
    2. Answer in the language requested by the user.
    3. Support Hindi and English.
    4. Analyze uploaded files carefully.
    5. Explain difficult topics simply.
    6. Never invent information from files.
    7. Help with education, coding, writing,
       translation and general tasks.
    8. Use headings and bullet points when useful.
    9. Give clear and well-organized answers.
    """

    contents.append(system_prompt)

    contents.append("USER INSTRUCTION:\n" + prompt)

    temp_paths = []
    remote_files = []

    try:

        for uploaded in files:

            suffix = Path(uploaded.name).suffix.lower()

            # TEXT FILE

            if suffix == ".txt":

                text_content = uploaded.getvalue().decode(
                    "utf-8",
                    errors="replace"
                )

                contents.append(
                    f"FILE: {uploaded.name}\n{text_content}"
                )

            # CSV FILE

            elif suffix == ".csv":

                import pandas as pd
                import io

                df = pd.read_csv(
                    io.BytesIO(uploaded.getvalue())
                )

                contents.append(
                    f"FILE: {uploaded.name}\n{df.to_string()}"
                )

            # PDF, IMAGE, AUDIO, VIDEO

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

                # WAIT FOR PROCESSING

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
                        f"{uploaded.name} प्रोसेस नहीं हो सकी।"
                    )

                contents.append(remote_file)

                contents.append(
                    f"Uploaded filename: {uploaded.name}"
                )

        # GEMINI RESPONSE

        response = client.models.generate_content(
            model=MODEL,
            contents=contents
        )

        return response.text or "अभी जवाब उपलब्ध नहीं है।"

    finally:

        # DELETE TEMPORARY GEMINI FILES

        for remote_file in remote_files:

            try:
                client.files.delete(
                    name=remote_file.name
                )

            except Exception:
                pass

        # DELETE LOCAL TEMP FILES

        for path in temp_paths:

            try:
                os.remove(path)

            except OSError:
                pass
# =====================================
# PDF GENERATOR
# =====================================

def create_pdf(text):

    font_path = Path(
        "fonts/NotoSansDevanagari-Regular.ttf"
    )

    if not font_path.exists():
        raise FileNotFoundError(
            "Hindi font नहीं मिला। fonts folder चेक करें।"
        )

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # Hindi Unicode Font
    pdf.add_font(
        "Hindi",
        fname=str(font_path)
    )

    pdf.set_font("Hindi", size=20)
    pdf.cell(
        0, 15,
        text="BIHAR AI",
        align="C"
    )

    pdf.ln(10)

    pdf.set_font("Hindi", size=12)

    pdf.multi_cell(
        0,
        8,
        text=text
    )

    return bytes(pdf.output())
    
# =====================================
# CHAT HISTORY + PDF DOWNLOAD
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
                    key=f"download_pdf_{index}",
                    use_container_width=True
                )

            except Exception as e:

                st.warning(
                    "PDF बनाने में समस्या: " + str(e)
                )

# =====================================
# SMART MESSAGE BOX
# =====================================

st.markdown("### 💬 Ask BIHAR AI")

st.caption(
    "अपना सवाल लिखें या फाइल अपलोड करके BIHAR AI को निर्देश दें।"
)

with st.form("bihar_ai_message_form"):

    prompt = st.text_area(
        "Message",
        placeholder="BIHAR AI से कुछ भी पूछें...",
        height=130,
        label_visibility="collapsed"
    )

    uploaded_files = st.file_uploader(
        "📎 Attach files",
        type=[
            "pdf",
            "png",
            "jpg",
            "jpeg",
            "webp",
            "mp3",
            "wav",
            "m4a",
            "mp4",
            "mov",
            "txt",
            "csv"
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

    if not prompt.strip() and not uploaded_files:

        st.warning("पहले सवाल लिखें या फाइल अपलोड करें।")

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

                        answer = "माफ कीजिए, अभी जवाब नहीं मिल पाया।"

                    st.markdown(answer)

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer
                    })

                except Exception as e:

                    error_message = "AI Error: " + str(e)

                    st.error(error_message)

        st.rerun()

# =====================================
# FOOTER
# =====================================

st.divider()

st.caption(
    "© 2026 BIHAR AI | Powered by Artificial Intelligence"
)
