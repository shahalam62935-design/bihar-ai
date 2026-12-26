import streamlit as st
import os
import re
import time
import tempfile
import mimetypes
import io

from pathlib import Path

import pandas as pd

from google import genai
from google.genai import types

from fpdf import FPDF


# ==========================================
# BIHAR AI ASSISTANT 5.0
# ==========================================

st.set_page_config(
    page_title="BIHAR AI",
    page_icon="🤖",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent

FONT_PATH = (
    BASE_DIR / "fonts" /
    "NotoSansDevanagari-Regular.ttf"
)

MODEL = "gemini-3.5-flash-lite"

MAX_FILE_SIZE = 200 * 1024 * 1024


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
        f"Gemini API Error: {e}"
    )

    st.stop()


# ==========================================
# SESSION STATE
# ==========================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "chat_count" not in st.session_state:
    st.session_state.chat_count = 1


# ==========================================
# SYSTEM PROMPT
# ==========================================

SYSTEM_PROMPT = """
You are BIHAR AI 5.0.

You are an intelligent personal AI assistant.

RULES:

1. Answer in the user's language.
2. Use simple Hindi when the user speaks Hindi.
3. Use clear headings and subheadings.
4. Explain difficult topics step by step.
5. Use examples when useful.
6. Format answers with Markdown.
7. Give accurate information.
8. Never invent facts.
9. Understand previous conversation.
10. Analyze uploaded files carefully.
11. Explain images and documents.
12. Help with education and coding.
13. Give useful and complete answers.
14. Mention uncertainty when information is unclear.
15. For web search questions, use search results
    when Google Search is enabled.
"""


# ==========================================
# PREMIUM DARK UI
# ==========================================

st.markdown("""
<style>

.stApp {
    background: #212121 !important;
    color: white !important;
}

.block-container {
    max-width: 950px;
    padding-top: 2rem;
    padding-bottom: 4rem;
}

.main-title {
    text-align: center;
    font-size: 36px;
    font-weight: 800;
    color: white;
}

.subtitle {
    text-align: center;
    color: #AAAAAA;
    font-size: 14px;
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
    line-height: 1.8 !important;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background: #171717 !important;
}

[data-testid="stSidebar"] * {
    color: white !important;
}

[data-testid="stSidebar"] button {
    background: #252525 !important;
    border: 1px solid #444 !important;
    border-radius: 10px !important;
}

/* CHAT */

[data-testid="stChatMessage"] {
    background: #262626 !important;
    border: 1px solid #3A3A3A !important;
    border-radius: 16px !important;
    padding: 16px !important;
    margin-bottom: 14px !important;
}

/* CODE */

[data-testid="stChatMessage"] pre {
    background: #111111 !important;
    border: 1px solid #444 !important;
    border-radius: 12px !important;
}

[data-testid="stChatMessage"] code {
    color: #8BE9FD !important;
}

/* INPUT */

[data-testid="stTextArea"] textarea {
    background: #303030 !important;
    color: white !important;
    -webkit-text-fill-color: white !important;
    border: 1px solid #555 !important;
    border-radius: 14px !important;
}

/* FILE UPLOAD */

[data-testid="stFileUploader"] {
    background: #252525 !important;
    border: 1px solid #444 !important;
    border-radius: 14px !important;
    padding: 12px !important;
}

[data-testid="stFileUploader"] section {
    background: #252525 !important;
}

[data-testid="stFileUploader"] * {
    color: white !important;
}

/* FORM */

[data-testid="stForm"] {
    background: #262626 !important;
    border: 1px solid #444 !important;
    border-radius: 18px !important;
    padding: 15px !important;
}

/* BUTTON */

.stButton button {
    background: #303030 !important;
    color: white !important;
    border: 1px solid #555 !important;
    border-radius: 10px !important;
}

/* SEND */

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

/* DOWNLOAD */

[data-testid="stDownloadButton"] button {
    background: linear-gradient(
        90deg,
        #1565FF,
        #00A8E8
    ) !important;

    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    width: 100% !important;
}

/* DIVIDER */

hr {
    border-color: #444 !important;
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
    'Your Personal AI Assistant 5.0'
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

        st.session_state.chat_count += 1

        st.rerun()

    if st.button(
        "🗑️ Clear Chat",
        use_container_width=True
    ):

        st.session_state.messages = []

        st.rerun()

    st.divider()

    st.subheader("Features")

    features = [
        "💬 Smart AI Chat",
        "🧠 Conversation Memory",
        "📄 PDF Analysis",
        "🖼️ Image Understanding",
        "🎥 Video Analysis",
        "🎵 Audio Analysis",
        "💻 Coding Assistant",
        "🌐 Language Assistant",
        "🔎 Google Web Search",
        "📊 Excel Analyzer",
        "🧮 Smart Calculator",
        "📝 Chat Export"
    ]

    for feature in features:
        st.write(feature)

    st.divider()

    st.caption("BIHAR AI Version 5.0")


# ==========================================
# EXCEL AND CSV ANALYSIS
# ==========================================

def analyze_table_file(uploaded):

    filename = uploaded.name.lower()

    data = uploaded.getvalue()

    if filename.endswith(".csv"):

        df = pd.read_csv(
            io.BytesIO(data)
        )

    elif filename.endswith(".xlsx"):

        df = pd.read_excel(
            io.BytesIO(data)
        )

    else:

        raise ValueError(
            "Unsupported spreadsheet format."
        )

    summary = df.head(300).to_string(
        index=False
    )

    info = (
        f"FILE NAME: {uploaded.name}\n"
        f"ROWS: {len(df)}\n"
        f"COLUMNS: {len(df.columns)}\n"
        f"COLUMN NAMES: {list(df.columns)}\n\n"
        f"DATA:\n{summary}"
    )

    return info

# ==========================================
# AI RESPONSE FUNCTION
# ==========================================

def ask_bihar_ai(user_text, uploaded_files=None):

    # YAHAN AI RESPONSE KA POORA CODE AAYEGA

    pass
    
# ==========================================
# PDF GENERATOR
# ==========================================

def create_pdf(text):

    if not FONT_PATH.exists():
        raise FileNotFoundError(
            "Hindi font नहीं मिली। fonts folder चेक करें।"
        )

        # PREVIOUS CONVERSATION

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

        # CURRENT MESSAGE

        current_parts = [
            types.Part.from_text(
                text=prompt
            )
        ]

        # FILE PROCESSING

        for uploaded in files:

            filename = uploaded.name

            data = uploaded.getvalue()

            if len(data) > MAX_FILE_SIZE:

                raise ValueError(
                    f"{filename} 200 MB से बड़ी है।"
                )

            suffix = Path(filename).suffix.lower()

            # TXT

            if suffix == ".txt":

                text_data = data.decode(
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

            # CSV / EXCEL

            elif suffix in [".csv", ".xlsx"]:

                table_data = analyze_table_file(
                    uploaded
                )

                current_parts.append(
                    types.Part.from_text(
                        text=table_data
                    )
                )

            # PDF / IMAGE / AUDIO / VIDEO

            else:

                mime_type = (
                    uploaded.type
                    or mimetypes.guess_type(filename)[0]
                    or "application/octet-stream"
                )

                with tempfile.NamedTemporaryFile(
                    delete=False,
                    suffix=suffix
                ) as temp:

                    temp.write(data)

                    temp_path = temp.name

                temp_paths.append(temp_path)

                remote_file = client.files.upload(
                    file=temp_path
                )

                remote_files.append(remote_file)

                # WAIT FOR PROCESSING

                start_time = time.time()

                while (
                    remote_file.state
                    and remote_file.state.name == "PROCESSING"
                ):

                    if time.time() - start_time > 300:

                        raise TimeoutError(
                            f"{filename} processing timeout."
                        )

                    time.sleep(2)

                    remote_file = client.files.get(
                        name=remote_file.name
                    )

                if (
                    remote_file.state
                    and remote_file.state.name == "FAILED"
                ):

                    raise Exception(
                        f"{filename} process नहीं हो सकी।"
                    )

                current_parts.append(
                    types.Part.from_uri(
                        file_uri=remote_file.uri,
                        mime_type=(
                            remote_file.mime_type
                            or mime_type
                        )
                    )
                )

        contents.append(
            types.Content(
                role="user",
                parts=current_parts
            )
        )

        # GOOGLE SEARCH

        tools = None

        if use_web_search:

            tools = [
                types.Tool(
                    google_search=types.GoogleSearch()
                )
            ]

        # GENERATE AI ANSWER

        response = client.models.generate_content(

            model=MODEL,

            contents=contents,

            config=types.GenerateContentConfig(

                system_instruction=SYSTEM_PROMPT,

                temperature=0.7,

                max_output_tokens=8192,

                tools=tools

            )

        )

        return (
            response.text
            or "माफ कीजिए, जवाब उपलब्ध नहीं है।"
        )

    finally:

        # DELETE GEMINI FILES

        for remote_file in remote_files:

            try:

                client.files.delete(
                    name=remote_file.name
                )

            except Exception:
                pass

        # DELETE TEMPORARY FILES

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
            "Hindi font नहीं मिली। fonts folder चेक करें।"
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

            except Exception:

                st.caption(
                    "PDF बनाने के लिए Hindi font जरूरी है।"
                )


# ==========================================
# CHAT EXPORT
# ==========================================

if st.session_state.messages:

    chat_text = ""

    for message in st.session_state.messages:

        role = (
            "YOU"
            if message["role"] == "user"
            else "BIHAR AI"
        )

        chat_text += (
            f"\n\n{role}\n"
            f"{message['content']}\n"
        )

    st.download_button(

        "📝 Download Full Chat",

        data=chat_text,

        file_name="BIHAR_AI_Conversation.txt",

        mime="text/plain",

        key="chat_export"

    )


# ==========================================
# CHAT INPUT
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
            "csv",
            "xlsx"
        ],

        accept_multiple_files=True

    )

    use_web_search = st.checkbox(

        "🌐 Enable Google Web Search",

        value=False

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

        previous_history = list(
            st.session_state.messages
        )

        # SAVE USER MESSAGE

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

            if use_web_search:

                st.caption(
                    "🌐 Google Web Search Enabled"
                )

        # AI ANSWER

        with st.chat_message("assistant"):

            with st.spinner(
                "🤖 BIHAR AI जवाब तैयार कर रहा है..."
            ):

                try:

                    answer = ask_bihar_ai(

                        user_text,

                        uploaded_files or [],

                        previous_history,

                        use_web_search

                    )

                    if not answer.strip():

                        answer = (
                            "माफ कीजिए, जवाब उपलब्ध नहीं है।"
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
