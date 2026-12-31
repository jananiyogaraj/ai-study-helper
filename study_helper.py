import json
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

# ---- Quiz from the same photo ----
st.subheader("Quiz me on this photo")
if st.button("Create quiz"):
    if not key or not photo:
        st.error("Enter your API key and upload a photo.")
    else:
        prompt = (f"Make 5 multiple choice questions from this image in simple {language}. "
                  "Return only a JSON list. Each item has: question, options (4 strings), "
                  "answer (index 0 to 3).")
        try:
            with st.spinner("Making questions..."):
                client = genai.Client(api_key=key.strip())
                reply = client.models.generate_content(
                    model=MODEL,
                    contents=[types.Part.from_bytes(data=photo.getvalue(), mime_type=photo.type), prompt],
                    config=types.GenerateContentConfig(response_mime_type="application/json"))
            st.session_state.quiz = json.loads(reply.text)
            st.session_state.quiz_id = st.session_state.get("quiz_id", 0) + 1
        except Exception as e:
            st.error(f"Could not make the quiz: {e}")

quiz = st.session_state.get("quiz")
if quiz:
    with st.form("quiz_form"):
        picks = [st.radio(f"{n + 1}. {q['question']}", range(len(q["options"])),
                          format_func=lambda i, q=q: q["options"][i], index=None,
                          key=f"q{st.session_state.quiz_id}_{n}")
                 for n, q in enumerate(quiz)]
        if st.form_submit_button("Check my score"):
            st.success(f"Score: {sum(p == q['answer'] for p, q in zip(picks, quiz))} / {len(quiz)}")
            for n, q in enumerate(quiz):
                st.write(f"{n + 1}. Correct answer: {q['options'][q['answer']]}")

# ---- Important questions from previous year papers ----
st.subheader("Important questions from old papers")
st.caption("Upload 2 or more papers of the same subject. This shows what repeated; it cannot predict your exam.")
papers = st.file_uploader("Question papers (photo or PDF)", type=["jpg", "jpeg", "png", "pdf"],
                          accept_multiple_files=True)
if st.button("Find important questions"):
    if not key or len(papers) < 2:
        st.error("Enter your API key and upload at least 2 files.")
    else:
        parts = []
        for p in papers:
            parts += [f"File: {p.name}", types.Part.from_bytes(data=p.getvalue(), mime_type=p.type)]
        parts.append(
            "These are previous year question papers. Several files may be pages of one paper, "
            "so tell papers apart by the exam date printed on them. Using only these files: "
            "1) list questions or topics that appear in more than one paper, with the exam dates, "
            "most repeated first; 2) list other important topics to revise. Do not invent questions "
            f"or claim they will be asked. If something is unreadable, say so. Answer in simple {language}.")
        try:
            with st.spinner("Comparing the papers..."):
                client = genai.Client(api_key=key.strip())
                reply = client.models.generate_content(model=MODEL, contents=parts)
            st.markdown(reply.text or "No answer came back. Try clearer files.")
        except Exception as e:
            st.error(f"Gemini request failed: {e}")
