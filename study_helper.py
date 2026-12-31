import json
import streamlit as st
from google import genai
from google.genai import types

MODEL = "gemini-3.8-flash"  # change here if Google renames the model

QUIZ = "Quiz me"
PAPERS = "Important questions from old papers"
TASKS = {
    "Explain the diagram": "Explain this diagram: name each part and how they connect.",
    "Derive the formula": "Identify the formula, define each symbol and derive it step by step. State any assumptions.",
    "Summarize the notes": "Summarize these notes in 5 to 10 points and list keywords.",
    "Likely exam questions": "Write 5 likely exam questions from this, with short answers.",
    QUIZ: "Make 5 multiple choice questions from this. Return only a JSON list. Each item has: "
          "question, options (4 strings), answer (index 0 to 3).",
    PAPERS: "These are previous year question papers. Several files may be pages of one paper, so tell "
            "papers apart by the exam date. List questions or topics repeated across papers with the "
            "dates, most repeated first, then other important topics. Do not invent questions or "
            "claim they will be asked.",
}

st.title("AI study helper")
st.caption("1. Upload  2. Choose what you need  3. Press Go. AI can make mistakes, so check with your textbook.")

try:
    key = st.secrets["GEMINI_API_KEY"]  # set in Streamlit settings, never in GitHub
except Exception:
    key = st.text_input("Gemini API key", type="password")

files = st.file_uploader("Photos or PDFs", type=["jpg", "jpeg", "png", "pdf"], accept_multiple_files=True)
task = st.selectbox("What do you need?", list(TASKS))
if task == PAPERS:
    st.info("Upload 2 or more papers of the same subject.")
language = st.radio("Answer language", ["English", "Tamil"], horizontal=True)

# Clear the old answer when the files, task or language change
current = (tuple(f.file_id for f in files), task, language)
if st.session_state.get("current") != current:
    st.session_state.current = current
    st.session_state.result = None

if st.button("Go"):
    if not key or not files:
        st.error("Upload a file first." if key else "Enter your API key.")
    elif task == PAPERS and len(files) < 2:
        st.error("Upload at least 2 files.")
    else:
        parts = []
        for f in files:
            parts += [f"File: {f.name}", types.Part.from_bytes(data=f.getvalue(), mime_type=f.type)]
        parts.append(f"You are helping an engineering student. {TASKS[task]} Answer in simple {language}. "
                     "If something is unclear, say so instead of guessing.")
        config = types.GenerateContentConfig(response_mime_type="application/json") if task == QUIZ else None
        try:
            with st.spinner("Please wait..."):
                client = genai.Client(api_key=key.strip())
                reply = client.models.generate_content(model=MODEL, contents=parts, config=config)
            st.session_state.result = json.loads(reply.text) if task == QUIZ else reply.text
            st.session_state.run = st.session_state.get("run", 0) + 1
        except Exception as e:
            st.error(f"Gemini request failed: {e}")

result = st.session_state.result
if result and task == QUIZ:
    with st.form("quiz_form"):
        picks = [st.radio(f"{n + 1}. {q['question']}", range(len(q["options"])),
                          format_func=lambda i, q=q: q["options"][i], index=None,
                          key=f"q{st.session_state.run}_{n}")
                 for n, q in enumerate(result)]
        if st.form_submit_button("Check my score"):
            st.success(f"Score: {sum(p == q['answer'] for p, q in zip(picks, result))} / {len(result)}")
            for n, q in enumerate(result):
                st.write(f"{n + 1}. Correct answer: {q['options'][q['answer']]}")
elif result:
    st.markdown(result)
