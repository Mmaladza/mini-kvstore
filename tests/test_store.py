import time
import tempfile, os
from kvstore import KVStore
from kvstore.persistence import dump, load

def test_set_get():
    db = KVStore()
    db.set("k", "v")
    assert db.get("k") == "v"

def test_ttl_expiry():
    db = KVStore()
    db.set("x", 1, ttl=0.05)
    assert db.get("x") == 1
    time.sleep(0.1)
    assert db.get("x") is None

def test_incr():
    db = KVStore()
    assert db.incr("counter") == 1
    assert db.incr("counter", 4) == 5
    assert db.decr("counter", 2) == 3

def test_list():
    db = KVStore()
    db.rpush("q", 1, 2, 3)
    assert db.lrange("q") == [1, 2, 3]
    assert db.llen("q") == 3

def test_hash():
    db = KVStore()
    db.hset("user:1", "name", "Alice")
    db.hset("user:1", "age", 30)
    assert db.hget("user:1", "name") == "Alice"
    assert db.hgetall("user:1") == {"name": "Alice", "age": 30}

def test_persistence(tmp_path):
    db = KVStore()
    db.set("a", 1); db.set("b", [1,2,3])
    path = str(tmp_path / "store.json")
    n = dump(db, path)
    assert n == 2
    db2 = KVStore()
    load(db2, path)
    assert db2.get("a") == 1
    assert db2.get("b") == [1, 2, 3]
