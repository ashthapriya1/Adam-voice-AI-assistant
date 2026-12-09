
import os
import time
import httpx

from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai import errors

from command_router import route_command
from tool_registry import TOOL_DECLARATIONS, execute_tool


load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")


client = genai.Client(
    api_key=API_KEY,
    http_options=types.HttpOptions(
        timeout=10000,
        retry_options=types.HttpRetryOptions(
            attempts=1
        )
    )
) if API_KEY else None


MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-3.5-flash",
    "gemini-3.1-flash-lite"
]



SYSTEM_PROMPT = """
You are Adam, a helpful personal AI voice assistant.

Answer questions accurately and in simple English.
Keep responses concise, preferably under 80 words.
Avoid markdown because your answers are read aloud.

Use previous conversation messages to understand context.

TOOL USAGE RULES:

1. Use tools only when necessary to fulfill the
   user's current request.

2. Do not call a tool simply because the user
   mentions a city, location, or college.

3. Use get_weather only when the user explicitly
   or implicitly requests current weather conditions.

4. For weather comparisons, retrieve weather data
   for every relevant city before comparing them.

5. Use conversation history to resolve references
   such as the user's college city, but do not
   repeat previous tool calls unnecessarily.

6. For greetings, personal introductions, general
   knowledge questions, and ordinary conversation,
   respond directly without calling any tools.

7. If the required city is unclear, ask the user
   for clarification instead of guessing.

EXAMPLES:

User: I study at IIT Bhilai.
Action: Respond directly. Do not call any tool.

User: I live in Bokaro.
Action: Respond directly. Do not call any tool.

User: Where is Delhi?
Action: Respond directly. Do not call any tool.

User: What is the weather in Delhi?
Action: Call get_weather with city Delhi.

User: Compare the current weather of Bokaro and Bhilai.
Action: Call get_weather for both cities.

User: What is the weather at my college?
Action: Resolve the college city from conversation
history and call get_weather if the city is known.

User: What is machine learning?
Action: Respond directly. Do not call any tool.

ACCURACY RULES:

Never invent live weather information.

If a tool fails, clearly explain the limitation.

You do not have general internet search access.

Never claim that you used a tool unless you
actually did.

If you are unsure about something, acknowledge it.
"""



conversation_history = []

MAX_HISTORY = 20
MAX_TOOL_ROUNDS = 3
MAX_TOOL_CALLS = 6


def save_conversation(user_message, answer):

    model_message = types.Content(
        role="model",
        parts=[
            types.Part.from_text(text=answer)
        ]
    )

    conversation_history.extend([
        user_message,
        model_message
    ])

    if len(conversation_history) > MAX_HISTORY:

        del conversation_history[:-MAX_HISTORY]


def generate_with_tools(model, messages, tool_cache):

    working_messages = list(messages)
    tool_call_count = 0

    for round_number in range(MAX_TOOL_ROUNDS + 1):

        print(f"[AI] Generation round: {round_number + 1}")

        response = client.models.generate_content(
            model=model,
            contents=working_messages,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                temperature=0.5,
                tools=[TOOL_DECLARATIONS],
                automatic_function_calling=(
                    types.AutomaticFunctionCallingConfig(
                        disable=True
                    )
                )
            )
        )

        function_calls = response.function_calls or []

        if not function_calls:

            if response.text:
                return response.text

            raise ValueError("Empty AI response.")

        if round_number >= MAX_TOOL_ROUNDS:
            raise ValueError("Tool round limit reached.")

        if tool_call_count + len(function_calls) > MAX_TOOL_CALLS:
            raise ValueError("Tool call limit reached.")

        # Preserve the model's original function calls.

        working_messages.append(
            response.candidates[0].content
        )

        function_response_parts = []

        for function_call in function_calls:

            tool_call_count += 1

            name = function_call.name
            arguments = dict(function_call.args or {})

            cache_key = (
                name,
                repr(sorted(arguments.items()))
            )

            if cache_key in tool_cache:

                print(f"[TOOL CACHE] Reusing {name}")

                result = tool_cache[cache_key]

            else:

                result = execute_tool(name, arguments)

                if result.get("success") is True:
                    tool_cache[cache_key] = result

            response_part = types.Part.from_function_response(
                name=name,
                response=result
            )

            if function_call.id:
                response_part.function_response.id = (
                    function_call.id
                )

            function_response_parts.append(
                response_part
            )

        working_messages.append(
            types.Content(
                role="user",
                parts=function_response_parts
            )
        )

    raise ValueError("Unable to complete tool execution.")


def ask_ai(question):

    user_message = types.Content(
        role="user",
        parts=[
            types.Part.from_text(text=question)
        ]
    )

    # Step 1: Try local command routing.

    local_response = route_command(question)

    if local_response is not None:

        save_conversation(
            user_message,
            local_response
        )

        return local_response

    # Step 2: Validate API configuration.

    if client is None:
        raise ValueError("Gemini API key is missing.")

    messages = conversation_history + [user_message]

    total_start_time = time.perf_counter()

    # Shared only across this question's fallback attempts.

    tool_cache = {}

    # Step 3: Try available AI models.

    for model in MODELS:

        print(f"[AI] Trying model: {model}")

        start_time = time.perf_counter()

        try:

            answer = generate_with_tools(
                model,
                messages,
                tool_cache
            )

            save_conversation(
                user_message,
                answer
            )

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
                raise

        except ValueError as e:

            print(f"[AI] Generation error: {e}")
            print("[AI] Trying next available model.")

        finally:

            elapsed_time = (
                time.perf_counter() - start_time
            )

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

    return (
        "Sorry, the AI service is temporarily "
        "unavailable. Please try again later."
    )


def clear_memory():

    conversation_history.clear()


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
