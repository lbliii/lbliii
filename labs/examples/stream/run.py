# /// script
# requires-python = ">=3.14,<3.15"
# dependencies = ["bengal-pounce==0.11.2","fastapi==0.168.3"]
# ///

"""Time a direct FastAPI stream on loopback. No proxy required."""
import socket
import subprocess
import sys
import time
from urllib.request import urlopen

with socket.socket() as sock:
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
server = subprocess.Popen([sys.executable, "-m", "pounce", "serve", "--app", "ticks:app",
                           "--host", "127.0.0.1", "--port", str(port), "--workers", "2",
                           "--worker-mode", "async"])
try:
    for _ in range(100):
        if server.poll() is not None:
            raise RuntimeError("Server exited")
        try:
            response = urlopen(f"http://127.0.0.1:{port}/ticks", timeout=6)
            break
        except OSError:
            time.sleep(0.1)
    else:
        raise TimeoutError("Local server did not respond")
    with response:
        start = time.monotonic()
        for i in range(3):
            line = response.readline()
            print(f"{time.monotonic()-start:.2f} s", line.decode().strip(), flush=True)
            assert line == f"{i}\n".encode()
finally:
    server.terminate()
    server.wait(10)
