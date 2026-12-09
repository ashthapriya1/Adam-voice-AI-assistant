
from datetime import datetime


def get_current_time() -> str:
    """Returns the current local system time."""

    print("[TOOL] Executing get_current_time")

    current_time = datetime.now()

    return current_time.strftime("%I:%M %p")


def get_current_date() -> str:
    """Returns the current local system date."""

    print("[TOOL] Executing get_current_date")

    current_date = datetime.now()

    return current_date.strftime("%A, %d %B %Y")


if __name__ == "__main__":

    print("Current time:", get_current_time())

    print("Current date:", get_current_date())
