"""Local comparison app. Keep this diagnostic endpoint on loopback."""

import json
import os
import sys
import threading
import uuid

# A unique marker for each import, independent of the process ID.
CACHE = (uuid.uuid4().hex, "immutable lookup data")


async def app(scope, receive, send):
    if scope["type"] == "lifespan":
        while True:
            event = await receive()
            if event["type"] == "lifespan.startup":
                await send({"type": "lifespan.startup.complete"})
            elif event["type"] == "lifespan.shutdown":
                await send({"type": "lifespan.shutdown.complete"})
                return
    if scope["type"] != "http":
        return
    record = {
        "pid": os.getpid(),
        "thread": threading.get_ident(),
        "marker": CACHE[0],
        "gil_enabled": sys._is_gil_enabled(),
    }
    await send(
        {
            "type": "http.response.start",
            "status": 200,
            "headers": [(b"content-type", b"application/json")],
        }
    )
    await send({"type": "http.response.body", "body": json.dumps(record).encode()})
