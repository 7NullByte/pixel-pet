import base64, hashlib, hmac, html, re, time, unicodedata
from urllib.parse import parse_qs, urlsplit

WALK = [(752,0,848,320),(0,432,3344,528),(600,320,1000,680),(752,680,848,1884),(528,310,592,432),(1120,300,1184,432),(176,356,320,416),(224,390,288,432),(144,528,192,688),(152,688,184,756),(0,1360,3344,1456),(2400,0,2496,1884),(1984,240,2056,432),(1880,100,2160,260),(2880,320,2952,432),(2780,300,3060,360),(1984,528,2056,660),(1992,660,2048,840),(2496,840,2800,912),(2760,760,3040,1000),(360,1120,432,1360),(240,1080,560,1160),(360,1456,432,1680),(260,1640,540,1720),(2840,1456,2912,1640),(2720,1620,3040,1720),(1120,1456,1192,1600),(1040,1580,1320,1700)]
POND = (800, 460, 90, 70)
BAD = ("kurw", "chuj", "huj", "pierdol", "pierdal", "jeb", "pizd", "cwel", "szmat", "dziwk", "skurw",
       "fuck", "shit", "bitch", "cunt", "nigg", "fagg", "porn", "whore")

def walkable(x, y):
    cx, cy, rx, ry = POND
    if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 < 1:
        return False
    return any(a <= x <= c and b <= y <= d for a, b, c, d in WALK)

def normal(word):
    word = word.lower().replace("ł", "l").translate(str.maketrans("013457@$", "oieastas"))
    return "".join(c for c in unicodedata.normalize("NFKD", word) if c.isalpha())

def clean(text):
    text = " ".join(str(text).split())[:120]
    text = re.sub(r"(?i)(https?://|www\.)\S+|\b\S+\.(com|pl|net|org|gg|io|xyz)\b\S*", "[link]", text)
    text = re.sub(r"(?<!\S)(?:\S[ .\-_]){2,}\S(?!\S)", lambda m: re.sub(r"[ .\-_]", "", m[0]), text)
    # Letters may be stretched ("fuuu..."), but never dropped: "night" is not a match for a double g.
    bad = re.compile("|".join("".join(c + "+" for c in b) for b in BAD))
    return " ".join("***" if bad.search(normal(w)) else w for w in text.split())

def pet_link(readme, login):
    for url in re.findall(r"https?://[^\s\"')<>]+/api/pet\?[^\s\"')<>]+", html.unescape(readme)):
        q = {k: v[0] for k, v in parse_qs(urlsplit(url).query).items()}
        if q.get("user", "").lower() == login.lower():
            return q
    return None

def sign(login, secret, ttl=7 * 86400):
    body = base64.urlsafe_b64encode(f"{login}|{int(time.time()) + ttl}".encode()).decode()
    return body + "." + hmac.new(secret.encode(), body.encode(), hashlib.sha256).hexdigest()

def verify(token, secret):
    body, _, mac = token.partition(".")
    if not secret or not hmac.compare_digest(mac, hmac.new(secret.encode(), body.encode(), hashlib.sha256).hexdigest()):
        return None
    login, expires = base64.urlsafe_b64decode(body).decode().split("|")
    return login if int(expires) > time.time() else None
