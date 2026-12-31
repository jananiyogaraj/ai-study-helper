import streamlit as st
from google import genai
from google.genai import types

MODEL = "gemini-3.8-flash"  # change here if Google renames the model

TASKS = {
    "Explain the diagram": "Explain this diagram: name each part and how they connect.",
    "Derive the formula": "Identify the formula, define each symbol and derive it step by step. State any assumptions.",
    "Summarize the notes": "Summarize these notes in 5 to 10 points and list keywords.",
    "Likely exam questions": "Write 5 likely exam questions from this, with short answers.",
}

st.title("AI study helper")
st.caption("Upload a photo of a diagram, formula or notes. AI can make mistakes, so check with your textbook.")

try:
    key = st.secrets["GEMINI_API_KEY"]  # set in Streamlit settings, never in GitHub
except Exception:
    key = st.text_input("Gemini API key", type="password")
photo = st.file_uploader("Photo", type=["jpg", "jpeg", "png"])
if photo:
    st.image(photo)
task = st.selectbox("What do you need?", list(TASKS))
language = st.radio("Answer language", ["English", "Tamil"], horizontal=True)

if st.button("Explain"):
    if not key or not photo:
        st.error("Enter your API key and upload a photo.")
    else:
        prompt = (f"You are helping an engineering student. {TASKS[task]} "
                  f"Answer in simple {language}. If anything in the image is unclear, "
                  "say so instead of guessing.")
        try:
            with st.spinner("Reading the photo..."):
                client = genai.Client(api_key=key.strip())  # keep a reference so it stays open
                reply = client.models.generate_content(
                    model=MODEL,
                    contents=[types.Part.from_bytes(data=photo.getvalue(), mime_type=photo.type), prompt])
            st.markdown(reply.text or "No answer came back. Try a clearer photo.")
        except Exception as e:
            st.error(f"Gemini request failed: {e}")
