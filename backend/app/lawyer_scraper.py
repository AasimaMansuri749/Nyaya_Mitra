"""Scrapes cyber-crime lawyers for a city from LawRato (its robots.txt allows these pages).

city is found by reverse-geocoding the user's coordinates (OpenStreetMap Nominatim); results are cached per city.
LawRato does not publish lawyers' own phone numbers, so contact goes through the profile page.
"""
import re
import time
from concurrent.futures import ThreadPoolExecutor

import requests
from bs4 import BeautifulSoup

HEADERS = {"User-Agent": "NyayMitra-LawyerFinder/1.0 (student project)"}
CACHE_TTL = 6 * 3600
_cache = {}
# Cities whose official name differs from the one LawRato uses in its URLs
ALIASES = {"bengaluru": "bangalore", "gurugram": "gurgaon", "mysuru": "mysore", "thiruvananthapuram": "trivandrum",
           "prayagraj": "allahabad", "kochi": "cochin", "mangaluru": "mangalore", "vadodara": "baroda"}


def _text(node):
    return re.sub(r"\s+", " ", node.get_text(" ", strip=True)) if node else ""


def city_from_coords(lat, lon):
    """Candidate city names for a coordinate, most specific first."""
    r = requests.get("https://nominatim.openstreetmap.org/reverse", headers=HEADERS, timeout=10,
                     params={"lat": lat, "lon": lon, "format": "jsonv2", "zoom": 10, "addressdetails": 1})
    r.raise_for_status()
    a = r.json().get("address", {})
    names = [a.get(k) for k in ("city", "town", "municipality", "state_district", "county", "village")]
    names = [re.sub(r" (District|Division)$", "", n) for n in names if n]
    return names + [n[4:] for n in names if n.startswith("New ")]


def _profile_details(url):
    """Practice areas and courts from a lawyer's profile page ([] on any failure)."""
    try:
        soup = BeautifulSoup(requests.get(url, headers=HEADERS, timeout=12).text, "html.parser")
    except requests.RequestException:
        return [], []
    h = next((h for h in soup.find_all("h2") if _text(h) == "Practice Areas"), None)
    areas = [_text(sp) for sp in h.parent.find_all("span", style=re.compile("font-size:18px"))] if h else []
    h = next((h for h in soup.find_all("h2") if _text(h) == "Courts"), None)
    ul = h.find_next("ul") if h else None
    courts = [_text(li) for li in ul.find_all("li")] if ul else []
    return areas[:5], courts[:4]


def _city_page(city):
    slug = re.sub(r"[^a-z0-9]+", "-", ALIASES.get(city.lower(), city.lower())).strip("-")
    r = requests.get(f"https://lawrato.com/cyber-crime-lawyers/{slug}", headers=HEADERS, timeout=15)
    return BeautifulSoup(r.text, "html.parser") if r.status_code == 200 else None


def _parse_card(card):
    link = card.find("a", href=True)
    reviews = re.search(r"(\d+)\+?\s*user ratings", _text(card))
    rating = re.search(r"\d(?:\.\d+)?", _text(card.select_one(".score")))
    return {
        "name": re.sub(r"^Advocate\s+", "Adv. ", _text(card.select_one(".media-heading"))),
        "profile_url": link["href"] if link else "",
        "address": _text(card.select_one(".location")),
        "rating": float(rating.group()) if rating else 0.0,
        "reviews": int(reviews.group(1)) if reviews else 0,
        "experience": _text(card.select_one(".experience")),
        "speciality": re.sub(r"^Practice area & skills\s*", "", _text(card.select_one(".area-skill"))),
    }


def find_lawyers(lat, lon, limit=6):
    """{city, lawyers[]} for the user's city; raises LookupError if no listing exists."""
    for city in city_from_coords(lat, lon):
        key = city.lower()
        hit = _cache.get(key)
        if hit and time.time() - hit[0] < CACHE_TTL:
            return hit[1]
        soup = _city_page(city)
        cards = soup.select(".lawyer-item") if soup else []
        if not cards:
            continue
        lawyers = [_parse_card(c) for c in cards[:limit]]
        with ThreadPoolExecutor(max_workers=limit) as pool:
            for lw, (areas, courts) in zip(lawyers, pool.map(lambda x: _profile_details(x["profile_url"]), lawyers)):
                lw["practice_areas"], lw["courts"] = areas, courts
        result = {"city": city, "source": "LawRato", "lawyers": lawyers}
        _cache[key] = (time.time(), result)
        return result
    raise LookupError("No cyber crime lawyers listed for your area.")
