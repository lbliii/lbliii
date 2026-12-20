import asyncio
from fastapi import FastAPI
from fastapi.responses import StreamingResponse

api = FastAPI()

@api.get("/ticks")
async def ticks():
    async def lines():
        for i in range(3):
            yield f"{i}\n"
            await asyncio.sleep(1)
    return StreamingResponse(lines(), media_type="text/plain")

async def app(scope, receive, send):
    # This demo has no per-worker setup or cleanup.
    if scope["type"] in {
        "pounce.worker.startup",
        "pounce.worker.draining",
        "pounce.worker.shutdown",
    }:
        return
    await api(scope, receive, send)
