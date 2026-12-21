# /// script
# requires-python = ">=3.14,<3.15"
# dependencies = ["bengal-chirp==0.15.3", "httpx"]
# ///
import asyncio
import httpx
from app import app


async def check():
    swap = {"HX-Request": "true", "HX-Target": "results"}
    restore = {**swap, "HX-History-Restore-Request": "true"}
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                 base_url="http://localhost") as client:
        for action, headers in [("Visit", {}), ("Filter", swap), ("Back", restore)]:
            # The tempting shortcut decides based on a single request header.
            shortcut_form = headers.get("HX-Request") != "true"
            response = await client.get("/search?q=ap", headers=headers)
            form = "<form" in response.text
            assert response.status_code == 200
            assert form == (action != "Filter")
            assert "apricot" in response.text and "pear" not in response.text
            print(action, "| form with shortcut:", shortcut_form, "| Chirp Page:", form)


asyncio.run(check())
