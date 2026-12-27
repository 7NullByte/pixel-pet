import json, os, urllib.request

class StoreError(OSError):
    pass

def env(*names):
    for name in names:
        value = os.environ.get(name, "").strip().strip("\"'").strip()
        if value:
            return value
    return ""

def credentials():
    return (env("UPSTASH_REDIS_REST_URL", "KV_REST_API_URL"),
            env("UPSTASH_REDIS_REST_TOKEN", "KV_REST_API_TOKEN"))

def command(*args):
    url, token = credentials()
    if not url or not token:
        return None
    try:
        req = urllib.request.Request(url, json.dumps(args).encode(),
                                     {"Authorization": "Bearer " + token, "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=5) as r:
            return json.load(r).get("result")
    except (OSError, ValueError) as e:
        reason = str(getattr(e, "code", "") or type(e).__name__)
        detail = e.read()[:200] if hasattr(e, "read") else e
        print("redis", args[0], reason, detail)
        raise StoreError(reason)

def load(key):
    try:
        value = command("GET", "pet:" + key.lower())
    except StoreError:
        return None
    return json.loads(value) if value else None

def save(key, state):
    try:
        command("SET", "pet:" + key.lower(), json.dumps(state))
    except StoreError:
        pass
