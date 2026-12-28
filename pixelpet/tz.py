import json, os, re, unicodedata, urllib.request
from functools import lru_cache
from datetime import timedelta, timezone
from html import unescape
from .cache import cached
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError, available_timezones

DEFAULT = timezone(timedelta(hours=1))
COUNTRIES = {"poland": "Warsaw", "polska": "Warsaw", "germany": "Berlin", "france": "Paris", "italy": "Rome",
             "spain": "Madrid", "netherlands": "Amsterdam", "belgium": "Brussels", "austria": "Vienna",
             "switzerland": "Zurich", "czechia": "Prague", "czech republic": "Prague", "slovakia": "Bratislava",
             "sweden": "Stockholm", "norway": "Oslo", "denmark": "Copenhagen", "finland": "Helsinki",
             "ukraine": "Kyiv", "lithuania": "Vilnius", "latvia": "Riga", "estonia": "Tallinn",
             "united kingdom": "London", "uk": "London", "england": "London", "ireland": "Dublin",
             "portugal": "Lisbon", "greece": "Athens", "romania": "Bucharest", "hungary": "Budapest",
             "turkey": "Istanbul", "japan": "Tokyo", "south korea": "Seoul", "china": "Shanghai",
             "india": "Kolkata"}

def plain(text):
    text = text.lower().replace("ł", "l")
    return "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c)).strip()

@lru_cache(maxsize=1)
def city_zones():
    return {z.rsplit("/", 1)[-1].replace("_", " ").lower(): z
             for z in sorted(available_timezones()) if "/" in z and not z.startswith("Etc/")}

def zone_for_location(location):
    zones = city_zones()
    parts = [plain(p) for p in re.split(r"[,/|]", location) if p.strip()]
    for part in parts:
        city = COUNTRIES.get(part, part).lower()
        if city in zones:
            try:
                return ZoneInfo(zones[city])
            except ZoneInfoNotFoundError:
                return None
    return None

def from_profile(html):
    location = re.search(r'aria-label="Home location: ([^"]*)"', html)
    zone = zone_for_location(unescape(location[1])) if location else None
    if zone:
        return zone
    offset = re.search(r'data-hours-ahead-of-utc="(-?[\d.]+)"', html)
    return timezone(timedelta(hours=float(offset[1]))) if offset else DEFAULT

def from_api(user):
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        return DEFAULT
    req = urllib.request.Request(f"https://api.github.com/users/{user}",
                                 headers={"User-Agent": "pixel-pet", "Authorization": "Bearer " + token})
    try:
        with urllib.request.urlopen(req, timeout=8) as r:
            return zone_for_location(json.load(r).get("location") or "") or DEFAULT
    except (OSError, ValueError, AttributeError):
        return DEFAULT

@cached(3600)
def user_timezone(user):
    req = urllib.request.Request(f"https://github.com/{user}", headers={"User-Agent": "pixel-pet"})
    try:
        with urllib.request.urlopen(req, timeout=8) as r:
            zone = from_profile(r.read().decode("utf-8", "replace"))
    except (OSError, ValueError):
        zone = DEFAULT
    # If the profile page changes or fails, the API still gives the location.
    return from_api(user) if zone is DEFAULT else zone
