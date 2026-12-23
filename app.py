import streamlit as st
import os
import re
import time
import tempfile
import mimetypes
from pathlib import Path

import pandas as pd

from google import genai
from google.genai import types
from fpdf import FPDF


# ==========================================
# BIHAR AI 4.0
# ADVANCED AI ASSISTANT
# ==========================================

st.set_page_config(
    page_title="BIHAR AI",
    page_icon="🤖",
    layout="wide"
)


BASE_DIR = Path(__file__).resolve().parent

FONT_PATH = (
    BASE_DIR
    / "fonts"
    / "NotoSansDevanagari-Regular.ttf"
)

MODEL = "gemini-3.5-flash-lite"


# ==========================================
# GEMINI API
# ==========================================

try:

    API_KEY = st.secrets["GEMINI_API_KEY"]

    client = genai.Client(
        api_key=API_KEY
    )

except Exception as e:

    st.error(
        "Gemini API Error: " + str(e)
    )

    st.stop()


# ==========================================
# SESSION STATE
# ==========================================

if "messages" not in st.session_state:
    st.session_state.messages = []


# ==========================================
# AI SYSTEM INSTRUCTIONS
# ==========================================

SYSTEM_PROMPT = """
You are BIHAR AI, an advanced personal AI assistant.

Your goal is to provide clear, intelligent,
helpful and well-organized answers.

RESPONSE RULES:

1. Reply in the same language as the user.

2. Use simple Hindi when the user speaks Hindi.

3. Use proper headings and subheadings.

4. Use Markdown formatting.

5. Make important points bold.

6. Use numbered lists when necessary.

7. Explain difficult topics step by step.

8. Give complete answers.

9. Never unnecessarily shorten answers.

10. Remember the previous conversation
    provided in the chat history.

11. Understand follow-up questions
    using previous messages.

12. For coding questions, provide
    properly formatted code blocks.

13. For educational questions,
    explain with simple examples.

14. Never invent information.

15. When files are uploaded,
    carefully analyze their contents.

16. If information is missing,
    clearly explain the limitation.

17. Be polite, professional and helpful.

18. Format replies like a high-quality
    conversational AI assistant.

19. Avoid unnecessary repetition.

20. Give the most useful answer first.
"""


# ==========================================
# PREMIUM DARK UI
# ==========================================

st.markdown("""
<style>

/* ATTACH FILE BOX DARK */

[data-testid="stFileUploader"] {
    background: #252525 !important;
    border: 1px solid #444444 !important;
    border-radius: 14px !important;
}

[data-testid="stFileUploader"] section,
[data-testid="stFileUploader"] section > div {
    background: #252525 !important;
}

[data-testid="stFileUploader"] button {
    background: #303030 !important;
    color: white !important;
    border: 1px solid #555555 !important;
}

/* NEW CHAT BUTTON DARK */

[data-testid="stSidebar"] button {
    background: #252525 !important;
    color: white !important;
    border: 1px solid #444444 !important;
    border-radius: 10px !important;
}

[data-testid="stSidebar"] button:hover {
    background: #383838 !important;
    border-color: #666666 !important;
}

[data-testid="stSidebar"] button p {
    color: white !important;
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
.stApp h1,
.stApp h2,
.stApp h3,
.stApp li,
.stApp label {
    color: #F5F5F5 !important;
}

.stApp p {
    line-height: 1.85 !important;
}

/* CHAT MESSAGE */

[data-testid="stChatMessage"] {
    background: #262626 !important;
    border: 1px solid #3A3A3A !important;
    border-radius: 16px !important;
    padding: 18px !important;
    margin-bottom: 15px !important;
}

[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] li {
    color: #FFFFFF !important;
    line-height: 1.9 !important;
}

[data-testid="stChatMessage"] h1,
[data-testid="stChatMessage"] h2,
[data-testid="stChatMessage"] h3 {
    color: #FFFFFF !important;
    font-weight: 750 !important;
}

/* CODE BLOCK */

[data-testid="stChatMessage"] pre {
    background: #111111 !important;
    border: 1px solid #444444 !important;
    border-radius: 12px !important;
}

[data-testid="stChatMessage"] code {
    color: #8BE9FD !important;
}

/* INPUT BOX */

[data-testid="stTextArea"] textarea {
    background: #303030 !important;
    color: white !important;
    -webkit-text-fill-color: white !important;
    border: 1px solid #555555 !important;
    border-radius: 14px !important;
}

/* FILE UPLOADER */

[data-testid="stFileUploader"] {
    background: #292929 !important;
    border: 1px solid #444444 !important;
    border-radius: 14px !important;
    padding: 12px !important;
}

[data-testid="stFileUploader"] * {
    color: white !important;
}

/* FORM */

[data-testid="stForm"] {
    background: #262626 !important;
    border: 1px solid #444444 !important;
    border-radius: 18px !important;
    padding: 15px !important;
}

/* SEND BUTTON */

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

/* PDF BUTTON */

[data-testid="stDownloadButton"] button {
    background: linear-gradient(
        90deg,
        #1565FF,
        #00A8E8
    ) !important;

    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    min-height: 45px !important;
    width: 100% !important;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background: #171717 !important;
}

[data-testid="stSidebar"] * {
    color: white !important;
}

/* ALERT */

[data-testid="stAlert"] {
    background: #252525 !important;
    color: white !important;
}

hr {
    border-color: #444444 !important;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# HEADER
# ==========================================

st.markdown(
    '<div class="main-title">🤖 BIHAR AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Your Personal AI Assistant 4.0'
    '</div>',
    unsafe_allow_html=True
)

st.divider()


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.title("🤖 BIHAR AI")

    st.caption("Advanced AI Assistant")

    if st.button(
        "➕ New Chat",
        use_container_width=True
    ):

        st.session_state.messages = []

        st.rerun()

    st.divider()

    st.subheader("Features")

    st.write("💬 Smart AI Chat")
    st.write("🧠 Conversation Memory")
    st.write("📄 PDF Analysis")
    st.write("🖼️ Image Understanding")
    st.write("🎥 Video Analysis")
    st.write("🎵 Audio Analysis")
    st.write("💻 Coding Assistant")
    st.write("🌐 Language Assistant")

    st.divider()

    st.caption("BIHAR AI Version 4.0")


# ==========================================
# AI RESPONSE FUNCTION
# ==========================================

def ask_bihar_ai(prompt, files, history):

    contents = []

    temp_paths = []

    remote_files = []

    try:

        # Previous conversation

        for message in history:

            role = (
                "model"
                if message["role"] == "assistant"
                else "user"
            )

            contents.append(
                types.Content(
                    role=role,
                    parts=[
                        types.Part.from_text(
                            text=message["content"]
                        )
                    ]
                )
            )

        # Current user message

        current_parts = [
            types.Part.from_text(
                text=prompt
            )
        ]

        # Uploaded files

        for uploaded in files:

            filename = uploaded.name

            suffix = Path(filename).suffix.lower()

            if suffix == ".txt":

                text_data = uploaded.getvalue().decode(
                    "utf-8",
                    errors="replace"
                )

                current_parts.append(
                    types.Part.from_text(
                        text=(
                            f"FILE: {filename}\n"
                            + text_data[:200000]
                        )
                    )
                )

            elif suffix == ".csv":

                import io

                df = pd.read_csv(
                    io.BytesIO(uploaded.getvalue())
                )

                current_parts.append(
                    types.Part.from_text(
                        text=(
                            f"FILE: {filename}\n"
                            + df.head(500).to_string()
                        )
                    )
                )

            else:

                with tempfile.NamedTemporaryFile(
                    delete=False,
                    suffix=suffix
                ) as temp:

                    temp.write(
                        uploaded.getvalue()
                    )

                    temp_path = temp.name

                temp_paths.append(temp_path)

                remote_file = client.files.upload(
                    file=temp_path
                )

                remote_files.append(remote_file)

                # Wait for processing

                while (
                    remote_file.state
                    and remote_file.state.name == "PROCESSING"
                ):

                    time.sleep(2)

                    remote_file = client.files.get(
                        name=remote_file.name
                    )

                if (
                    remote_file.state
                    and remote_file.state.name == "FAILED"
                ):

                    raise Exception(
                        f"{filename} प्रोसेस नहीं हो सकी।"
                    )

                current_parts.append(
                    types.Part.from_uri(
                        file_uri=remote_file.uri,
                        mime_type=remote_file.mime_type
                    )
                )

        contents.append(
            types.Content(
                role="user",
                parts=current_parts
            )
        )

        # Generate response

        response = client.models.generate_content(
            model=MODEL,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                temperature=0.7,
                max_output_tokens=8192
            )
        )

        return (
            response.text
            or "माफ कीजिए, अभी जवाब उपलब्ध नहीं है।"
        )

    finally:

        # Delete temporary Gemini files

        for remote_file in remote_files:

            try:

                client.files.delete(
                    name=remote_file.name
                )

            except Exception:
                pass

        # Delete local temporary files

        for path in temp_paths:

            try:

                os.remove(path)

            except OSError:
                pass


# ==========================================
# PDF GENERATOR
# ==========================================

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

    pdf.set_text_shaping(True)

    pdf.set_title(
        "BIHAR AI Answer"
    )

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

    pdf.ln(20)

    pdf.set_font(
        "Hindi",
        size=12
    )

    # Remove emoji characters that may
    # not exist in the Hindi font.

    clean_text = re.sub(
        r"[\U00010000-\U0010ffff]",
        "",
        str(text)
    )

    pdf.multi_cell(
        w=0,
        h=8,
        text=clean_text
    )

    return bytes(pdf.output())


# ==========================================
# DISPLAY CHAT HISTORY
# ==========================================

for index, message in enumerate(
    st.session_state.messages
):

    with st.chat_message(
        message["role"]
    ):

        st.markdown(
            message["content"]
        )

        if message["role"] == "assistant":

            try:

                pdf_data = create_pdf(
                    message["content"]
                )

                st.download_button(
                    label="📥 Download PDF",
                    data=pdf_data,
                    file_name=(
                        f"BIHAR_AI_Answer_{index}.pdf"
                    ),
                    mime="application/pdf",
                    key=f"pdf_{index}",
                    use_container_width=True
                )

            except Exception as e:

                st.caption(
                    "PDF उपलब्ध नहीं: " + str(e)
                )


# ==========================================
# MESSAGE INPUT
# ==========================================

st.markdown("### 💬 Ask BIHAR AI")

st.caption(
    "अपना सवाल लिखें या कोई फाइल अपलोड करें।"
)

with st.form(
    "bihar_ai_form",
    clear_on_submit=True
):

    prompt = st.text_area(
        "Message",
        placeholder="BIHAR AI से कुछ भी पूछें...",
        height=120,
        label_visibility="collapsed"
    )

    uploaded_files = st.file_uploader(
        "📎 Attach Files",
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


# ==========================================
# SEND MESSAGE
# ==========================================

if send_button:

    if not prompt.strip() and not uploaded_files:

        st.warning(
            "पहले सवाल लिखें या फाइल अपलोड करें।"
        )

    else:

        user_text = prompt.strip()

        if not user_text:

            user_text = (
                "अपलोड की गई फाइलों का "
                "विश्लेषण करके समझाओ।"
            )

        # Save previous conversation
        # before adding the new message.

        previous_history = list(
            st.session_state.messages
        )

        st.session_state.messages.append({
            "role": "user",
            "content": user_text
        })

        with st.chat_message("user"):

            st.markdown(user_text)

            for file in uploaded_files or []:

                st.caption(
                    "📎 " + file.name
                )

        with st.chat_message("assistant"):

            with st.spinner(
                "🤖 BIHAR AI जवाब तैयार कर रहा है..."
            ):

                try:

                    answer = ask_bihar_ai(
                        user_text,
                        uploaded_files or [],
                        previous_history
                    )

                    if not answer.strip():

                        answer = (
                            "माफ कीजिए, जवाब नहीं मिल पाया।"
                        )

                    st.markdown(answer)

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer
                    })

                except Exception as e:

                    error_message = (
                        "AI Error: " + str(e)
                    )

                    st.error(error_message)

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": error_message
                    })

        st.rerun()


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "© 2026 BIHAR AI | Powered by Artificial Intelligence"
)
