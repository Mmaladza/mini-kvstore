"""
Minimal line-protocol TCP server for mini-kvstore.

Protocol:
  SET key value [EX seconds]
  GET key
  DEL key
  EXISTS key
  KEYS [pattern]
  INCR key [amount]
  PING
  QUIT
"""
import socket, threading
from kvstore import KVStore

db = KVStore()


def handle(conn: socket.socket, addr):
    with conn:
        f = conn.makefile("rwb", buffering=0)
        for raw in f:
            line = raw.decode().strip()
            if not line: continue
            parts = line.split()
            cmd   = parts[0].upper() if parts else ""
            try:
                if cmd == "PING":
                    f.write(b"+PONG
")
                elif cmd == "SET":
                    ttl = None
                    if len(parts) >= 5 and parts[3].upper() == "EX":
                        ttl = float(parts[4])
                    db.set(parts[1], " ".join(parts[2:3]), ttl=ttl)
                    f.write(b"+OK
")
                elif cmd == "GET":
                    v = db.get(parts[1])
                    f.write(f"${v}
".encode() if v is not None else b"$-1
")
                elif cmd == "DEL":
                    f.write(f":{int(db.delete(parts[1]))}
".encode())
                elif cmd == "EXISTS":
                    f.write(f":{int(db.exists(parts[1]))}
".encode())
                elif cmd == "KEYS":
                    pat = parts[1] if len(parts) > 1 else "*"
                    keys = db.keys(pat)
                    out  = "
".join(keys)
                    f.write(f"*{len(keys)}
{out}
".encode())
                elif cmd == "INCR":
                    amt = int(parts[2]) if len(parts) > 2 else 1
                    f.write(f":{db.incr(parts[1], amt)}
".encode())
                elif cmd == "QUIT":
                    f.write(b"+BYE
"); break
                else:
                    f.write(f"-ERR unknown command: {cmd}
".encode())
            except Exception as e:
                f.write(f"-ERR {e}
".encode())


def start(host="127.0.0.1", port=6399):
    with socket.socket() as srv:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind((host, port))
        srv.listen(32)
        print(f"mini-kvstore listening on {host}:{port}")
        while True:
            conn, addr = srv.accept()
            threading.Thread(target=handle, args=(conn, addr), daemon=True).start()


if __name__ == "__main__":
    start()
