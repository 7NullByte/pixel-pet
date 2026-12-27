"""Rules of the multiplayer map: chat filter, walkable ground, README check, sessions."""
import base64, hashlib, hmac, html, re, time, unicodedata
from urllib.parse import parse_qs, urlsplit

WALK = [(752,0,848,320),(0,432,1671,528),(600,320,1000,680),(752,680,848,940),(528,310,592,432),(1120,300,1184,432),(176,356,320,416),(224,390,288,432),(144,528,192,688),(152,688,184,756)]
BAD = ("kurw", "chuj", "huj", "pierdol", "pierdal", "jeb", "pizd", "cwel", "szmat", "dziwk", "skurw",
       "fuck", "shit", "bitch", "cunt", "nigg", "fagg", "porn", "whore")

def walkable(x, y):
    if ((x - 800) / 90) ** 2 + ((y - 460) / 70) ** 2 < 1:  # fountain
        return False
    return any(a <= x <= c and b <= y <= d for a, b, c, d in WALK)

def normal(word):
    word = word.lower().replace("ł", "l").translate(str.maketrans("013457@$", "oieastas"))
    word = "".join(c for c in unicodedata.normalize("NFKD", word) if c.isalpha())
    return re.sub(r"(.)\1+", r"\1", word)

def clean(text):
    """Returns the message with links removed and profanity replaced by stars."""
    text = " ".join(str(text).split())[:120]
    text = re.sub(r"(?i)(https?://|www\.)\S+|\b\S+\.(com|pl|net|org|gg|io|xyz)\b\S*", "[link]", text)
    # letters typed one by one ("k u r w a") are checked as one word
    text = re.sub(r"(?<!\S)(?:\S[ .\-_]){2,}\S(?!\S)", lambda m: re.sub(r"[ .\-_]", "", m[0]), text)
    bad = [normal(b) for b in BAD]
    return " ".join("***" if any(b in normal(w) for b in bad) else w for w in text.split())

def pet_link(readme, login):
    """Query of the player's own pet link in the profile README, or None."""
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
