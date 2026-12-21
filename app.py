import streamlit as st
import os
import time
import tempfile
from pathlib import Path
from google import genai

# =====================================
# BIHAR AI ASSISTANT 1.0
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
# SESSION
# =====================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "uploaded_files" not in st.session_state:
    st.session_state.uploaded_files = []

# =====================================
# DESIGN
# =====================================

# =====================================
# PREMIUM BIHAR AI DESIGN
# =====================================

st.markdown("""
/* DARK CHAT INPUT BOX */

[data-testid="stChatInput"] {
    background-color: #303030 !important;
    border: 1px solid #555555 !important;
    border-radius: 18px !important;
}

[data-testid="stChatInput"] textarea {
    background-color: #303030 !important;
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    font-size: 17px !important;
}

[data-testid="stChatInput"] textarea::placeholder {
    color: #AAAAAA !important;
}

/* DARK TEXT AREA */

.stTextArea textarea {
    background-color: #303030 !important;
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}

/* DARK UPLOAD BOX */

[data-testid="stFileUploader"] {
    background-color: #303030 !important;
    color: white !important;
}
<style>

.stApp {
    background: #212121;
    color: #FFFFFF;
}

/* Main Area */

.block-container {
    max-width: 950px;
    padding-top: 2rem;
    padding-bottom: 5rem;
}

/* Header */

.main-title {
    text-align: center;
    font-size: 36px;
    font-weight: 800;
    color: #FFFFFF;
}

.subtitle {
    text-align: center;
    color: #BBBBBB;
    font-size: 15px;
}

/* All Text */

p, label, span, div {
    font-family: Arial, sans-serif;
}

/* Input Box */

/* CHAT BOX DARK DESIGN */

[data-testid="stChatMessage"] {
    background-color: #252525 !important;
    border: 1px solid #444444 !important;
    border-radius: 16px !important;
    padding: 18px !important;
    margin-bottom: 18px !important;
}

/* CHAT TEXT CLEAR */

[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] span,
[data-testid="stChatMessage"] li,
[data-testid="stChatMessage"] strong,
[data-testid="stChatMessage"] div {
    color: #FFFFFF !important;
    font-size: 17px !important;
    line-height: 1.8 !important;
}

/* AI HEADINGS */

[data-testid="stChatMessage"] h1,
[data-testid="stChatMessage"] h2,
[data-testid="stChatMessage"] h3 {
    color: #38BDF8 !important;
}
.stTextArea textarea::placeholder {
    color: #AAAAAA !important;
}

/* File Upload */

[data-testid="stFileUploader"] {
    background: #303030;
    border: 1px solid #555555;
    border-radius: 15px;
    padding: 12px;
    color: white !important;
}

[data-testid="stFileUploader"] * {
    color: white !important;
}

/* Buttons */

.stButton button {
    background: #FFFFFF;
    color: #111111;
    border: none;
    border-radius: 25px;
    font-size: 16px;
    font-weight: bold;
    padding: 12px;
    width: 100%;
}

.stButton button:hover {
    background: #DDDDDD;
    color: #000000;
}

/* Chat Messages */

[data-testid="stChatMessage"] {
    background: #303030;
    border-radius: 15px;
    padding: 15px;
    margin-bottom: 12px;
}

/* Sidebar */

[data-testid="stSidebar"] {
    background: #171717;
}

[data-testid="stSidebar"] * {
    color: #FFFFFF;
}

/* Headings */

h1, h2, h3 {
    color: #FFFFFF !important;
}

/* Divider */

hr {
    border-color: #444444;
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

    st.write("Your Smart AI Assistant")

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

# =====================================
# CHAT HISTORY
# =====================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# =====================================
# UNIVERSAL FILE UPLOAD
# =====================================

st.subheader("📎 Upload Your Files")

uploaded_files = st.file_uploader(
    "Upload PDF, Image, Audio, Video or Text Files",
    type=[
        "pdf", "png", "jpg", "jpeg", "webp",
        "mp3", "wav", "m4a",
        "mp4", "mov",
        "txt", "csv"
    ],
    accept_multiple_files=True,
    help="अपनी फाइल अपलोड करें।"
)

# =====================================
# USER INSTRUCTION
# =====================================

st.subheader("💬 What should BIHAR AI do?")

prompt = st.text_area(
    "अपना निर्देश लिखें",
    placeholder="उदाहरण: इस PDF को पढ़कर 50 महत्वपूर्ण प्रश्न बनाओ...",
    height=110
)

# =====================================
# AI PROCESSING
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
    """

    contents.append(system_prompt)

    contents.append("USER INSTRUCTION:\n" + prompt)

    temp_paths = []
    remote_files = []

    try:

        for uploaded in files:

            suffix = Path(uploaded.name).suffix

            # Text files
            if suffix.lower() == ".txt":

                text_content = uploaded.getvalue().decode(
                    "utf-8", errors="replace"
                )

                contents.append(
                    f"FILE: {uploaded.name}\n{text_content}"
                )

            # CSV files
            elif suffix.lower() == ".csv":

                import pandas as pd
                import io

                df = pd.read_csv(
                    io.BytesIO(uploaded.getvalue())
                )

                contents.append(
                    f"FILE: {uploaded.name}\n{df.to_string()}"
                )

            # PDF, Image, Audio, Video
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

                # Wait for processing when required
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

        response = client.models.generate_content(
            model=MODEL,
            contents=contents
        )

        return response.text or "AI से कोई टेक्स्ट जवाब नहीं मिला।"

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
# =====================================
# SEND BUTTON
# =====================================

if st.button("🚀 Send to BIHAR AI", use_container_width=True):

    if not prompt.strip() and not uploaded_files:

        st.warning("पहले सवाल लिखें या फाइल अपलोड करें।")

    else:

        user_text = prompt.strip() or "Uploaded files का विश्लेषण करो।"

        st.session_state.messages.append({
            "role": "user",
            "content": user_text
        })

        with st.chat_message("user"):

            st.markdown(user_text)

            for file in uploaded_files:
                st.caption("📎 " + file.name)

        with st.chat_message("assistant"):

            with st.spinner("BIHAR AI काम कर रहा है..."):

                try:

                    answer = ask_bihar_ai(
                        user_text,
                        uploaded_files or []
                    )

                    if not answer or not answer.strip():

                        answer = "माफ कीजिए, अभी जवाब नहीं मिल पाया। कृपया दोबारा कोशिश करें।"

                    st.markdown(answer)

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer
                    })

                except Exception as e:

                    st.error("AI Error: " + str(e))


# =====================================
# FOOTER
# =====================================

st.divider()

st.caption(
    "© 2026 BIHAR AI | Powered by Artificial Intelligence"
)

# =====================================
# FOOTER
# =====================================

st.divider()

st.caption(
    "© 2026 BIHAR AI | Powered by Artificial Intelligence"
)
