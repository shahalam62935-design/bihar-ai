# ==========================================
# BIHAR AI - ADVANCED AI NOTES ENGINE
# ==========================================

import os
import time
import random
import streamlit as st

from google import genai
from google.genai import types


# ------------------------------------------
# 1. GEMINI CLIENT
# ------------------------------------------

@st.cache_resource
def get_gemini_client():

    api_key = st.secrets.get(
        "GEMINI_API_KEY",
        os.getenv("GEMINI_API_KEY")
    )

    if not api_key:
        raise ValueError(
            "Gemini API Key missing. "
            "Streamlit Secrets check karein."
        )

    return genai.Client(
        api_key=api_key
    )


# ------------------------------------------
# 2. ERROR CHECK
# ------------------------------------------

def is_temporary_error(error):

    message = str(error).lower()

    temporary_codes = [
        "429",
        "500",
        "502",
        "503",
        "504",
        "unavailable",
        "resource_exhausted",
        "timeout",
        "rate limit"
    ]

    return any(
        code in message
        for code in temporary_codes
    )


# ------------------------------------------
# 3. AI MODEL ENGINE
# ------------------------------------------

def generate_notes(transcript):

    if not transcript or not transcript.strip():
        raise ValueError("Transcript khali hai.")

    if len(transcript) > 100000:
        raise ValueError(
            "Transcript bahut lamba hai. "
            "Kripya chhote parts mein paste karein."
        )

    client = get_gemini_client()

    models = [
        "gemini-4-hydrogen",
        "gemini-3.8-flash",
        "gemini-3.5-flash-lite"
    ]

    prompt = f"""
You are BIHAR AI, an advanced educational assistant.

Create high-quality educational notes from the
following transcript.

LANGUAGE:
Easy Hindi with important English terminology.

NOTE STRUCTURE:

1. Chapter Introduction
2. Learning Objectives
3. Detailed Explanation
4. Important Definitions
5. Important Facts
6. Examples
7. Short Notes
8. Important Questions and Answers
9. 15 MCQ Questions
10. MCQ Answer Key
11. Quick Revision
12. Chapter Summary

SPECIAL INSTRUCTIONS:

- Explain every topic in simple Hindi.
- Use proper headings.
- Give examples wherever useful.
- Do not invent facts.
- Maintain factual accuracy.
- Highlight important examination points.
- Explain difficult English words in Hindi.
- Make notes useful for competitive exams.
- Keep the output well organized.

TRANSCRIPT:

{transcript}
"""

    errors = []

    for model in models:

        for attempt in range(2):

            try:

                response = client.models.generate_content(
                    model=model,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        temperature=0.3,
                        max_output_tokens=12000
                    )
                )

                result = response.text

                if result and result.strip():

                    return result

                raise ValueError(
                    "AI response empty hai."
                )

            except Exception as error:

                errors.append(
                    f"{model}: {str(error)}"
                )

                if is_temporary_error(error):

                    if attempt == 0:

                        wait = 5 + random.randint(0, 3)

                        time.sleep(wait)

                        continue

                    break

                if "404" in str(error):
                    break

                if "400" in str(error):
                    raise RuntimeError(
                        f"Request error: {error}"
                    )

                if "403" in str(error):
                    raise RuntimeError(
                        "API permission error. "
                        "API Key aur project check karein."
                    )

                raise RuntimeError(str(error))

    raise RuntimeError(
        "BIHAR AI ke sabhi configured models "
        "abhi response nahi de pa rahe hain.\n\n"
        + "\n".join(errors)
    )


# ------------------------------------------
# 4. MODEL AVAILABILITY CHECK
# ------------------------------------------

def check_available_models():

    client = get_gemini_client()

    available = []

    for model in client.models.list():

        name = getattr(model, "name", "")

        if name and "gemini" in name.lower():

            available.append(name)

    return available
