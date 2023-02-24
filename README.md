# mini-kvstore

In-memory key-value store with TTL, persistence, and a TCP server.

```python
from kvstore import KVStore
db = KVStore()
db.set('name', 'Alice', ttl=60)
print(db.get('name'))  # Alice
```
