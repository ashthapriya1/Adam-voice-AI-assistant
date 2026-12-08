
import pyttsx3
import speech_recognition as sr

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


if __name__ == "__main__":

    speak("Initializing Adam")

    with sr.Microphone() as source:
        print("Calibrating microphone. Please stay silent...")
        recognizer.adjust_for_ambient_noise(
            source, duration=2
        )

    print("Microphone ready.")

    while True:
        try:
            print("\nWaiting for wake word...")
            word = listen()

            print("You said:", word)

            if "adam" in word.split():

                speak("Yes, how can I help you?")

                command = listen()
                print("Your command:", command)

                if command in ["exit", "stop", "goodbye"]:
                    speak("Goodbye!")
                    break

                speak("You said " + command)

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
