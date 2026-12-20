import streamlit as st
from google import genai

st.set_page_config(
    page_title="BIHAR AI",
    page_icon="📚"
)

st.title("🚀 BIHAR AI")
st.subheader("Your Smart AI Teacher")

st.write("### 📚 AI Hindi Notes Generator")

try:
    api_key = st.secrets["GEMINI_API_KEY"]
    client = genai.Client(api_key=api_key)
except Exception:
    client = None

transcript = st.text_area(
    "Paste Your Video Transcript Here",
    height=250
)

if st.button("Generate Hindi Notes"):

    if not transcript.strip():
        st.warning("Please paste your transcript first.")

    elif client is None:
        st.error("Gemini API connection failed.")

    else:
        try:
            with st.spinner("BIHAR AI notes bana raha hai..."):

                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=(
                        "Is transcript ko simple Hindi mein "
                        "detailed study notes mein badlo. "
                        "Headings, important points aur summary do.\n\n"
                        + transcript[:30000]
                    )
                )

            st.success("Notes Successfully Created!")

            st.markdown("## 📝 आपके हिंदी नोट्स")
            st.markdown(response.text)

        except Exception as e:
            st.error(f"Error: {e}")
