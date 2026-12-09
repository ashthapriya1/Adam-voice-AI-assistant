
import requests


GEOCODING_URL = (
    "https://geocoding-api.open-meteo.com/v1/search"
)

WEATHER_URL = (
    "https://api.open-meteo.com/v1/forecast"
)


def get_coordinates(city: str) -> dict:
    """Retrieve geographical coordinates for a city."""

    params = {
        "name": city,
        "count": 1,
        "language": "en",
        "format": "json"
    }

    response = requests.get(
        GEOCODING_URL,
        params=params,
        timeout=10
    )

    response.raise_for_status()

    data = response.json()

    results = data.get("results", [])

    if not results:
        raise ValueError(f"City not found: {city}")

    location = results[0]

    return {
        "city": location["name"],
        "country": location.get("country"),
        "latitude": location["latitude"],
        "longitude": location["longitude"]
    }


def get_weather(city: str) -> dict:
    """Retrieve current weather conditions for a city."""

    print(f"[TOOL] Fetching weather for {city}")

    location = get_coordinates(city)

    params = {
        "latitude": location["latitude"],
        "longitude": location["longitude"],
        "current": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "apparent_temperature,"
            "wind_speed_10m"
        ),
        "timezone": "auto"
    }

    response = requests.get(
        WEATHER_URL,
        params=params,
        timeout=10
    )

    response.raise_for_status()

    data = response.json()

    current = data["current"]

    return {
        "city": location["city"],
        "country": location["country"],
        "temperature_celsius": current["temperature_2m"],
        "feels_like_celsius": current["apparent_temperature"],
        "humidity_percent": current["relative_humidity_2m"],
        "wind_speed_kmh": current["wind_speed_10m"],
        "local_time": current["time"]
    }


if __name__ == "__main__":

    while True:

        city = input("\nEnter city: ").strip()

        if city.lower() == "exit":
            break

        if not city:
            continue

        try:
            weather = get_weather(city)

            for key, value in weather.items():
                print(f"{key}: {value}")

        except (requests.RequestException, ValueError, KeyError) as e:
            print("Weather error:", e)
