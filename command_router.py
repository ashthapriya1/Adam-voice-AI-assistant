
import re

from tools import get_current_time, get_current_date


def route_command(command: str):

    command = command.lower().strip()
    command = re.sub(r"[^\w\s]", "", command)
    command = " ".join(command.split())

    time_commands = [
        "what time is it",
        "what time is it now",
        "what time is it right now",
        "what is the current time",
        "tell me the time",
        "current time"
    ]

    date_commands = [
        "what is todays date",
        "what is the date today",
        "what is the current date",
        "tell me todays date",
        "which day is it today",
        "what day is it today",
        "todays date",
        "current date"
    ]

    datetime_commands = [
        "tell me the current date and time",
        "what is the current date and time",
        "current date and time"
    ]

    if command in datetime_commands:

        print("[ROUTER] Local date and time tools")

        return (
            f"Today is {get_current_date()} "
            f"and the time is {get_current_time()}."
        )

    elif command in time_commands:

        print("[ROUTER] Local time tool")

        return f"The current time is {get_current_time()}."

    elif command in date_commands:

        print("[ROUTER] Local date tool")

        return f"Today is {get_current_date()}."

    return None


if __name__ == "__main__":

    while True:

        command = input("\nYou: ").strip()

        if command.lower() == "exit":
            break

        response = route_command(command)

        if response is None:
            print("Requires AI processing.")
        else:
            print("Adam:", response)
