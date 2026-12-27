"""Time zone: profile location, then the profile's UTC offset, then UTC+1."""
import re, unicodedata, urllib.request
from datetime import timedelta, timezone
from html import unescape
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError, available_timezones

DEFAULT = timezone(timedelta(hours=1))
# only countries with one main time zone; for others a city name or the profile offset is used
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

def zone_for_location(location):
    zones = {z.rsplit("/", 1)[-1].replace("_", " ").lower(): z
             for z in sorted(available_timezones()) if "/" in z and not z.startswith("Etc/")}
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

def user_timezone(user):
    req = urllib.request.Request(f"https://github.com/{user}", headers={"User-Agent": "pixel-pet"})
    try:
        with urllib.request.urlopen(req, timeout=8) as r:
            return from_profile(r.read().decode("utf-8", "replace"))
    except (OSError, ValueError):
        return DEFAULT
