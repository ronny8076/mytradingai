
import requests
import xml.etree.ElementTree as ET
from urllib.parse import quote


# Markets and their relevant economic news

NEWS_TOPICS = {
    "EUR/USD": [
        "US Federal Reserve CPI NFP economy",
        "European Central Bank ECB interest rates"
    ],

    "GBP/JPY": [
        "Bank of England UK inflation economy",
        "Bank of Japan BOJ interest rates yen"
    ],

    "XAU/USD": [
        "US Federal Reserve inflation interest rates gold",
        "US Treasury yields dollar gold market"
    ]
}


# Simple headline classification
# This is not an AI prediction model.

POSITIVE_WORDS = [
    "hawkish",
    "rate hike",
    "raises rates",
    "stronger than expected",
    "beats forecasts",
    "growth accelerates"
]

NEGATIVE_WORDS = [
    "dovish",
    "rate cut",
    "cuts rates",
    "weaker than expected",
    "misses forecasts",
    "recession",
    "contraction"
]


def classify_news(headline):

    text = headline.lower()

    positive = any(word in text for word in POSITIVE_WORDS)
    negative = any(word in text for word in NEGATIVE_WORDS)

    if positive and not negative:
        return "POTENTIALLY SUPPORTIVE"

    elif negative and not positive:
        return "POTENTIALLY NEGATIVE"

    else:
        return "NEUTRAL / UNCLEAR"


# Fetch news using Google News RSS

def fetch_news(query):

    url = (
        "https://news.google.com/rss/search?q="
        + quote(query)
        + "&hl=en-US&gl=US&ceid=US:en"
    )

    try:

        response = requests.get(
            url,
            timeout=15,
            headers={
                "User-Agent": "Mozilla/5.0"
            }
        )

        response.raise_for_status()

        root = ET.fromstring(response.content)

        articles = []

        for item in root.findall(".//item")[:5]:

            title = item.findtext("title")
            link = item.findtext("link")
            date = item.findtext("pubDate")

            if title:

                articles.append({
                    "headline": title,
                    "link": link,
                    "date": date
                })

        return articles

    except Exception as error:

        print("News fetching error:", error)

        return []


# Main News Agent

def news_agent():

    all_news = {}

    for market, queries in NEWS_TOPICS.items():

        print("\nFetching news for", market)

        market_articles = []
        seen = set()

        for query in queries:

            articles = fetch_news(query)

            for article in articles:

                if article["headline"] not in seen:

                    seen.add(article["headline"])

                    article["classification"] = classify_news(
                        article["headline"]
                    )

                    market_articles.append(article)

        all_news[market] = market_articles[:10]

    return all_news


# Run independently for testing

if __name__ == "__main__":

    results = news_agent()

    for market, articles in results.items():

        print("\n==========", market, "==========")

        for article in articles:

            print("\nHeadline:", article["headline"])
            print("Classification:", article["classification"])
            print("Date:", article["date"])
