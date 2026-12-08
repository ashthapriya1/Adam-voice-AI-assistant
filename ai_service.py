
import os
import time
import httpx

from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai import errors


# Load environment variables
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")


# Initialize Gemini client
client = genai.Client(
    api_key=API_KEY,
    http_options=types.HttpOptions(
        timeout=10000,
        retry_options=types.HttpRetryOptions(
            attempts=1
        )
    )
) if API_KEY else None


# Primary and fallback models
MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-3.5-flash",
    "gemini-3.1-flash-lite"
]


# System instructions
SYSTEM_PROMPT = """
You are Adam, a helpful personal AI voice assistant.

Answer questions accurately and in simple English.
Keep your responses concise, preferably under 80 words.
Avoid markdown formatting because your answers
will be read aloud.

Use previous conversation messages to understand context.

You do not have access to live internet search,
real-time weather, stock prices, or live information
through this AI service.

Never claim that you searched the internet or used
a tool unless you actually did.

Do not invent real-time information.
If you cannot verify something, clearly say so.
If you are unsure about something, acknowledge it.
"""


# Conversation memory
conversation_history = []

MAX_HISTORY = 20


# Generate response with model fallback
def ask_ai(question):

    if client is None:
        raise ValueError("Gemini API key is missing.")

    user_message = types.Content(
        role="user",
        parts=[types.Part.from_text(text=question)]
    )

    messages = conversation_history + [user_message]

    total_start_time = time.perf_counter()

    # Try each model in order
    for model in MODELS:

        print(f"[AI] Trying model: {model}")

        start_time = time.perf_counter()

        try:
            response = client.models.generate_content(
                model=model,
                contents=messages,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    temperature=0.5
                )
            )

            answer = response.text

            if not answer:
                print("[AI] Empty response.")
                continue

            model_message = types.Content(
                role="model",
                parts=[types.Part.from_text(text=answer)]
            )

            # Update memory only after success
            conversation_history.extend(
                [user_message, model_message]
            )

            # Maintain sliding window
            if len(conversation_history) > MAX_HISTORY:
                del conversation_history[:-MAX_HISTORY]

            print(f"[AI] Successful model: {model}")

            return answer

        except httpx.TimeoutException:

            print(f"[AI] Timeout: {model}")
            print("[AI] Trying next available model.")

        except errors.APIError as e:

            if e.code in [404, 429, 500, 502, 503, 504]:

                print(f"[AI] Model failed: {model}")
                print(f"[AI] Error code: {e.code}")
                print("[AI] Trying next available model.")

            else:
                # Do not hide unexpected API errors
                raise

        finally:

            elapsed_time = time.perf_counter() - start_time

            total_time = (
                time.perf_counter() - total_start_time
            )

            print(
                f"[Performance] Model request time: "
                f"{elapsed_time:.2f} seconds"
            )

            print(
                f"[Performance] Total elapsed time: "
                f"{total_time:.2f} seconds"
            )

    # All models failed
    return (
        "Sorry, the AI service is temporarily "
        "unavailable. Please try again later."
    )


# Clear conversation memory
def clear_memory():
    conversation_history.clear()


# Independent testing
if __name__ == "__main__":

    print("Adam AI conversation test")
    print("Type 'exit', 'stop' or 'goodbye' to stop.")
    print("Type 'clear memory' to reset the conversation.")

    while True:

        try:
            question = input("\nYou: ").strip()

            command = question.lower()

            if command in [
                "exit",
                "stop",
                "goodbye",
                "quit"
            ]:
                print("Adam: Goodbye!")
                break

            if command in [
                "clear memory",
                "reset memory",
                "forget conversation",
                "new conversation"
            ]:
                clear_memory()
                print("Adam: Conversation memory cleared.")
                continue

            if not question:
                continue

            answer = ask_ai(question)

            print("Adam:", answer)

        except errors.APIError as e:
            print("API error:", e)

        except (KeyboardInterrupt, EOFError):
            print("\nAdam: Goodbye!")
            break

        except Exception as e:
            print("Unexpected error:", e)
