import streamlit as st

st.set_page_config(
    page_title="BIHAR AI - Smart AI Teacher",
    page_icon="📚",
    layout="centered"
)

st.markdown("""
<style>
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}

.stApp {
    background: linear-gradient(135deg, #eaf4ff, #ffffff);
}

h1 {
    color: #1557a6;
    text-align: center;
}

h3 {
    text-align: center;
    color: #333333;
}
</style>
""", unsafe_allow_html=True)

st.title("🚀 BIHAR AI")
st.subheader("Your Smart AI Teacher")

st.write("### 📚 Video se Simple Hindi Notes banayein")

video_link = st.text_input("Paste YouTube Video Link")

if st.button("Generate Notes"):
    if video_link:
        st.success("Your Video Link Submitted!")
    else:
        st.warning("Please Paste Video Link")
