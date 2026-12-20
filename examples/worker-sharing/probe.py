"""Run from a 3.14t environment with the pinned server releases."""

import json
import os
import signal
import socket
import subprocess
import sys
import time
import urllib.request
from importlib.metadata import version
from pathlib import Path


def compare(server):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = str(sock.getsockname()[1])
    name = "bengal-pounce" if server == "pounce" else "uvicorn"
    cmd = [str(Path(sys.executable).parent / server)]
    if server == "pounce":
        cmd += ["serve", "--app"]
    cmd += ["worker_demo:app", "--workers", "2", "--host", "127.0.0.1", "--port", port]
    env = dict(os.environ, PYTHONPATH=str(Path(__file__).resolve().parent))
    proc = subprocess.Popen(
        cmd,
        cwd=Path(__file__).resolve().parent,
        env=env,
        start_new_session=True,
        stdout=subprocess.DEVNULL,
    )
    try:
        url = "http://127.0.0.1:" + port + "/"
        client = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        for _ in range(50):
            if proc.poll() is not None:
                raise RuntimeError("Server exited during startup")
            try:
                with client.open(url, timeout=1) as r:
                    json.load(r)
                break
            except OSError:
                time.sleep(0.1)
        time.sleep(0.5)
        records = []
        for _ in range(40):
            with client.open(url, timeout=2) as r:
                records.append(json.load(r))
        print(
            server,
            version(name),
            "requests",
            len(records),
            "unique processes",
            len({r["pid"] for r in records}),
            "request threads",
            len({(r["pid"], r["thread"]) for r in records}),
            "cache markers",
            len({r["marker"] for r in records}),
            "GIL enabled",
            {r["gil_enabled"] for r in records},
        )
    finally:
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                os.killpg(proc.pid, signal.SIGKILL)
                proc.wait()


if __name__ == "__main__":
    print(sys.version)
    for server in ("uvicorn", "pounce"):
        compare(server)
