
import pyttsx3
import speech_recognition as sr

engine = pyttsx3.init()
recognizer = sr.Recognizer()


def speak(text):
    engine.say(text)
    engine.runAndWait()


def listen():
    with sr.Microphone() as source:
        print("Adjusting for background noise...")
        recognizer.adjust_for_ambient_noise(source)

        print("Listening...")
        audio = recognizer.listen(
            source, timeout=5, phrase_time_limit=10
        )

    print("Recognizing...")
    command = recognizer.recognize_google(audio)
    return command


if __name__ == "__main__":
    speak("Initializing Adam. I am your personal AI assistant.")

    try:
        command = listen()
        print("You said:", command)

    except sr.WaitTimeoutError:
        print("No speech detected.")

    except sr.UnknownValueError:
        print("Sorry, I could not understand you.")

    except sr.RequestError as e:
        print("Speech recognition service error:", e)
