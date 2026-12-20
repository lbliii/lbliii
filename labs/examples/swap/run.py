# /// script
# requires-python = ">=3.14,<3.15"
# dependencies = ["bengal-chirp==0.15.3","httpx==0.29.0"]
# ///

import asyncio
import httpx
from app import app

async def check():
    headers = {"HX-Request": "true", "HX-Target": "errors"}
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                 base_url="http://localhost", headers=headers) as client:
        for title, status, text in [("Go", 422, "Use at least three characters"),
                                    ("Go home", 200, "Title looks good")]:
            response = await client.get("/check", params={"title": title})
            print(response.status_code, response.text)
            assert response.status_code == status and response.text.strip() == text

asyncio.run(check())
