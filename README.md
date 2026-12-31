# AI Study Helper

A web app that explains photos of diagrams, formulas and notes in English or Tamil. Mini project for B.Tech Artificial Intelligence and Data Science.

## Features

- Explain a diagram
- Derive a formula step by step
- Summarize notes and list keywords
- Suggest likely exam questions

## Built with

Python, Streamlit and the Google Gemini API (`google-genai`).

## Run locally

```
pip install -r requirements.txt
python -m streamlit run study_helper.py
```

Get an API key from Google AI Studio and paste it in the app. Never commit the key to GitHub.

## Deploy

Create an app on Streamlit Community Cloud from this repository with `study_helper.py` as the main file. To share one key with all users, add this under Secrets:

```
GEMINI_API_KEY = "your-key-here"
```

## Limitations

Answers can be wrong, so check them with a textbook. Do not upload personal information.
