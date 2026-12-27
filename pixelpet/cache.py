import threading, time
from functools import wraps


def cached(seconds, size=256):
    """Small thread-safe TTL cache with bounded memory usage."""
    def wrap(fn):
        items, lock = {}, threading.Lock()

        @wraps(fn)
        def inner(*args):
            now = time.monotonic()
            with lock:
                hit = items.get(args)
                if hit and hit[0] > now:
                    return hit[1]
                if hit:
                    items.pop(args, None)

            value = fn(*args)
            if value is not None:
                with lock:
                    # Remove expired entries before evicting a live one.
                    for key, (expires, _) in list(items.items()):
                        if expires <= now:
                            items.pop(key, None)
                    if len(items) >= size:
                        items.pop(next(iter(items)))
                    items[args] = (time.monotonic() + seconds, value)
            return value

        return inner
    return wrap
