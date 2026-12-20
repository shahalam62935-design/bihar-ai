import streamlit as st
from google import genai
from fpdf import FPDF
from io import BytesIO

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
                        "Create detailed study notes in simple Hindi. "
                        "Use headings, important points and summary.\n\n"
                        + transcript[:30000]
                    )
                )

                notes = response.text

                st.session_state["notes"] = notes

            st.success("Notes Successfully Created!")

        except Exception as e:
            st.error(f"Error: {e}")

if "notes" in st.session_state:

    notes = st.session_state["notes"]

    st.write("## 📝 आपके हिंदी नोट्स")
    st.markdown(notes)

    try:
        pdf = FPDF()
        pdf.add_page()

        pdf.add_font(
            "Hindi",
            fname="NotoSansDevanagari-Regular.ttf"
        )

        pdf.set_font("Hindi", size=18)

        with pdf.text_shaping():
            pdf.multi_cell(0, 12, "BIHAR AI - हिंदी नोट्स")

            pdf.ln(5)

            pdf.set_font("Hindi", size=12)

            pdf.multi_cell(0, 9, notes)

        pdf_data = bytes(pdf.output())

        st.download_button(
            label="📥 Download Hindi PDF",
            data=pdf_data,
            file_name="BIHAR_AI_Notes.pdf",
            mime="application/pdf"
        )

    except Exception as e:
        st.error(f"PDF Error: {e}")
