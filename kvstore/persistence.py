import json, time
from pathlib import Path


def dump(store, path: str) -> int:
    """Persist store to a JSON file. Returns number of keys saved."""
    data = {}
    now  = time.monotonic()
    with store._lock:
        for key, value in store._data.items():
            exp = store._expiry.get(key)
            if exp and exp <= now:
                continue  # skip expired
            data[key] = {
                "value": value,
                "ttl_remaining": round(exp - now, 3) if exp else None,
            }
    Path(path).write_text(json.dumps(data, indent=2, default=str))
    return len(data)


def load(store, path: str) -> int:
    """Load store from a JSON file. Returns number of keys loaded."""
    raw = json.loads(Path(path).read_text())
    now = time.monotonic()
    loaded = 0
    with store._lock:
        for key, entry in raw.items():
            store._data[key] = entry["value"]
            if entry.get("ttl_remaining") is not None:
                store._expiry[key] = now + float(entry["ttl_remaining"])
            loaded += 1
    return loaded
