import streamlit as st

st.set_page_config(
    page_title="BIHAR AI",
    page_icon="📚"
)

st.title("🚀 BIHAR AI")
st.subheader("Your Smart AI Teacher")

st.write("Video se Simple Hindi Notes banayein.")

video_link = st.text_input(
    "Paste YouTube Video Link"
)

if st.button("Generate Notes"):
    if video_link:
        st.success("Your Video Link Submitted!")
    else:
        st.warning("Please Paste Video Link")
