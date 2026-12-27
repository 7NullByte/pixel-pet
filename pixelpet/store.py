"""Optional saved progress (Upstash Redis REST). Without the env variables nothing is stored."""
import json, os, urllib.request

def command(*args):
    url, token = os.environ.get("UPSTASH_REDIS_REST_URL"), os.environ.get("UPSTASH_REDIS_REST_TOKEN")
    if not url or not token:
        return None
    req = urllib.request.Request(url, json.dumps(args).encode(), {"Authorization": "Bearer " + token})
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return json.load(r).get("result")
    except (OSError, ValueError):
        return None

def load(key):
    value = command("GET", "pet:" + key.lower())
    return json.loads(value) if value else None

def save(key, state):
    command("SET", "pet:" + key.lower(), json.dumps(state))
