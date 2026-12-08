
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

SYSTEM_PROMPT = """
You are Adam, a helpful personal AI voice assistant.

Answer questions accurately and in simple English.
Keep your responses concise, preferably under 80 words.
Avoid markdown formatting because your answers
will be read aloud.
If you are unsure about something, say so.
"""


def ask_ai(question):

    if not API_KEY:
        raise ValueError("Gemini API key is missing.")

    client = genai.Client(api_key=API_KEY)

    response = client.models.generate_content(
        model="gemini-3.1-flash-lite",
        contents=question,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.5
        )
    )

    return response.text or "Sorry, I could not generate an answer."


if __name__ == "__main__":

    question = input("Ask Adam: ")
    answer = ask_ai(question)

    print("Adam:", answer)
