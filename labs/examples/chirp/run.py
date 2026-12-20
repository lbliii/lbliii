# /// script
# requires-python = ">=3.14,<3.15"
# dependencies = ["bengal-chirp==0.15.3", "httpx"]
# ///
from app import app
import asyncio,httpx
async def check():
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url="http://localhost") as client:
        for headers in [{},{"HX-Request":"true","HX-Target":"results"}]:
            r=await client.get("/search?q=ap",headers=headers)
            print("Fragment" if headers else "Full page", r.status_code, r.headers.get("vary"))
            assert ("<form" in r.text)==(not headers) and "apricot" in r.text and "pear" not in r.text
asyncio.run(check())
