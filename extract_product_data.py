import requests
import json
from bs4 import BeautifulSoup
from urllib.parse import urlparse

HEADERS = {
    "User-Agent": "facebookexternalhit/1.1",
    "Accept-Language": "en-US,en;q=0.9",
}


def normalize_url(raw: str) -> str:
    raw = raw.strip()

    if not raw.startswith(("http://", "https://")):
        raw = "https://" + raw

    parsed = urlparse(raw)

    return parsed.geturl()


def extract_product_data(url: str) -> dict:
    normalized_url = normalize_url(url)
    r = requests.get(normalized_url, headers=HEADERS, timeout=10)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")

    data = {
        "title": None,
        "description": None,
        "image": None,
        "site": None,
        "brand": None,
        "rating": None,
        "rating_count": None,
    }

    def og(prop):
        tag = soup.find("meta", property=prop)
        return tag["content"] if tag and tag.get("content") else None

    data["title"] = og("og:title")
    data["description"] = og("og:description")
    data["image"] = og("og:image")
    data["site"] = og("og:site_name")

    for script in soup.find_all("script", type="application/ld+json"):
        try:
            json_data = json.loads(script.string)

            if isinstance(json_data, list):
                items = json_data
            else:
                items = [json_data]

            for item in items:
                if item.get("@type") == "Product":
                    data["title"] = data["title"] or item.get("name")
                    data["description"] = data["description"] or item.get("description")

                    brand = item.get("brand")
                    if isinstance(brand, dict):
                        data["brand"] = brand.get("name")
                    elif isinstance(brand, str):
                        data["brand"] = brand

                    rating = item.get("aggregateRating")
                    if isinstance(rating, dict):
                        data["rating"] = rating.get("ratingValue")
                        data["rating_count"] = rating.get("ratingCount")

                    offers = item.get("offers")
                    if isinstance(offers, dict):
                        data["price"] = offers.get("price")
        except Exception:
            continue

    return data
