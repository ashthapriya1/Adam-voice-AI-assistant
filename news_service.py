
import requests
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("NEWS_API_KEY")


def get_news():

    if not API_KEY:
        raise ValueError("News API key is missing.")

    url = "https://newsapi.org/v2/top-headlines"

    params = {
        "country": "us",
        "pageSize": 5
    }

    headers = {
        "X-Api-Key": API_KEY
    }

    response = requests.get(
        url,
        params=params,
        headers=headers,
        timeout=10
    )

    response.raise_for_status()

    data = response.json()

    articles = data.get("articles", [])

    headlines = []

    for article in articles:
        title = article.get("title")

        if title:
            headlines.append(title)

    return headlines


if __name__ == "__main__":
    for headline in get_news():
        print(headline)
