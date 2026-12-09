import pyttsx3
import speech_recognition as sr
import webbrowser
import music_library
import news_service
import requests
import ai_service
import httpx
import random
from google.genai import errors

recognizer = sr.Recognizer()
engine = pyttsx3.init()


def speak(text):
    print("Adam:", text)
    engine.say(text)
    engine.runAndWait()


def listen():
    with sr.Microphone() as source:
        print("Listening...")
        audio = recognizer.listen(
            source,
            timeout=8,
            phrase_time_limit=10
        )

    print("Recognizing...")
    command = recognizer.recognize_google(
        audio,
        language="en-IN"
    )

    return command.lower().strip()


def process_command(command):

    if "open google" in command:
        speak("Opening Google")
        webbrowser.open("https://www.google.com")

    elif "open youtube" in command:
        speak("Opening YouTube")
        webbrowser.open("https://www.youtube.com")

    elif "open github" in command:
        speak("Opening GitHub")
        webbrowser.open("https://github.com")

    elif "open linkedin" in command:
        speak("Opening LinkedIn")
        webbrowser.open("https://www.linkedin.com")

    elif "open spotify" in command:
        speak("Opening Spotify")
        webbrowser.open("https://open.spotify.com")

    elif command.startswith("play "):

        song = command[5:].strip()

        if song in music_library.music:
            speak("Playing " + song)
            link = music_library.music[song]
            webbrowser.open(link)

        else:
            speak("Sorry, this song is not in my music library.")

    elif "news" in command.split():

        speak("Fetching the latest available news.")

        try:
            headlines = news_service.get_news()

            if not headlines:
                speak("No news headlines are available.")

            else:
                speak("Here are the top headlines.")

                for i, headline in enumerate(headlines, start=1):
                    speak(f"Headline {i}. {headline}")

        except (requests.RequestException, ValueError) as e:
            print("News API error:", e)
            speak("Sorry, I could not fetch the news.")
    
    elif command in [
        "clear memory",
        "forget conversation",
        "reset memory",
        "new conversation"
    ]:
        ai_service.clear_memory()
        speak("Conversation memory cleared.")

   
    else:
        speak(random.choice([
            "Hmmmmmm...",
            "Umm...",
            "Hmmmm...",
            "Well..."
       ]))

        try:
            answer = ai_service.ask_ai(command)
            speak(answer)

        except httpx.TimeoutException:
            speak("The AI service took too long to respond.")

        except (errors.APIError, ValueError) as e:
            print("AI service error:", e)
            speak("Sorry, I could not generate a response.")

        except Exception as e:
            print("Unexpected AI error:", e)
            speak("Something went wrong with the AI service.")




if __name__ == "__main__":

    speak("Initializing Adam")

    with sr.Microphone() as source:
        print("Calibrating microphone. Please stay silent...")
        recognizer.adjust_for_ambient_noise(source, duration=2)

    print("Microphone ready.")

    active = False

    while True:

        try:

            if not active:

                print("\nWaiting for wake word...")

                word = listen()

                print("You said:", word)

                if "adam" in word.split():

                    active = True

                    speak("Yes, how can I help you?")

            else:

                print("\nWaiting for your command...")

                command = listen()

                print("Your command:", command)

                if command in ["exit", "stop", "goodbye"]:

                    speak("Goodbye!")
                    break

                elif command in ["go to sleep", "sleep", "standby"]:

                    active = False

                    speak("Going to standby mode. Call me when you need me.")

                else:

                    process_command(command)

        except sr.WaitTimeoutError:

            print("No speech detected.")

        except sr.UnknownValueError:

            print("Could not understand the audio.")

        except sr.RequestError as e:

            print("Speech recognition error:", e)
            break

        except KeyboardInterrupt:

            print("\nAdam stopped.")
            break
