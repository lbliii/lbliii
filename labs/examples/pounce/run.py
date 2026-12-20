# /// script
# requires-python = ">=3.14,<3.15"
# dependencies = ["bengal-pounce==0.11.2"]
# ///
"""Calculate a connection ceiling and exercise one real Pounce worker locally."""
import socket
import subprocess
import sys
import time
from urllib.request import urlopen

# Two replicas plus one extra during a rolling update.
available = 100 - 20
peak_replicas = 2 + 1
per_pool = 5 + 5
workers = available // (peak_replicas * per_pool)
print(f"{workers} independent pools per replica, {workers * peak_replicas * per_pool} peak slots")
assert workers == 2

with socket.socket() as sock:
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
server = subprocess.Popen([sys.executable, "-m", "pounce", "serve", "--app", "health:app",
                           "--host", "127.0.0.1", "--port", str(port), "--workers", "1"])
try:
    for attempt in range(80):
        if server.poll() is not None:
            raise RuntimeError("Server exited")
        try:
            with urlopen(f"http://127.0.0.1:{port}/", timeout=2) as response:
                assert response.status == 200
                print("Responding process and thread", response.read().decode())
            break
        except OSError:
            time.sleep(.1)
    else:
        raise TimeoutError("Local server did not answer")
finally:
    server.terminate()
    server.wait(10)
