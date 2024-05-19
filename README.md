# mini-kvstore

In-memory key-value store with TTL expiry, multiple data types, persistence and a TCP server.

## Usage

```python
from kvstore import KVStore

db = KVStore()

# Strings
db.set("name", "Alice", ttl=60)
print(db.get("name"))

# Counters
db.incr("visits")
db.incr("visits", 5)

# Lists
db.rpush("queue", "task1", "task2")
db.lrange("queue")

# Hashes
db.hset("user:1", "email", "alice@example.com")
db.hgetall("user:1")

# Pattern search
db.keys("user:*")
```

## Persistence

```python
from kvstore.persistence import dump, load
dump(db, "snapshot.json")
load(db, "snapshot.json")
```

## TCP Server

```bash
python -m kvstore.server        # default port 6399
```

Connect via netcat:
```
SET foo bar
GET foo
INCR counter
KEYS *
```

## Tests

```bash
pytest tests/ -v
```
