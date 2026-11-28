"""Rules Scout gatherer: a tiny WebRouter service for First Hour.

Base44 backend functions run TypeScript, and WebRouter is a Python library,
so this service runs WebRouter and Base44's getPlan function calls it.

It receives only public search queries (place + platform + topic) and
returns public page text. It never receives user data.

Run locally:   uvicorn main:app --port 8080
Env vars:      NIMBLE_API_KEY (read by WebRouter), SCOUT_KEY (shared secret with Base44)
"""

import os

from fastapi import FastAPI, Header, HTTPException
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel
from webrouter import AsyncWebRouter, Provider

app = FastAPI()


class Query(BaseModel):
    query: str
    include_domains: list[str]
    country: str | None = None


class GatherRequest(BaseModel):
    queries: list[Query]
    max_pages: int = 6


def _items(obj) -> list[dict]:
    """Normalise WebRouter's extract response into a list of dicts.

    If the field names differ in your installed version, check the
    WebRouter README and adjust here (ask Antigravity to do it).
    """
    data = jsonable_encoder(obj)
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        for key in ("results", "pages", "items", "data"):
            if isinstance(data.get(key), list):
                return data[key]
    return []


@app.get("/health")
async def health():
    return {"ok": True}


@app.post("/gather")
async def gather(req: GatherRequest, x_scout_key: str | None = Header(default=None)):
    expected = os.environ.get("SCOUT_KEY")
    if not expected or x_scout_key != expected:
        raise HTTPException(status_code=401)

    urls: list[str] = []
    async with AsyncWebRouter(Provider.NIMBLE) as router:
        for q in req.queries:
            res = await router.search(
                q.query,
                max_results=5,
                include_domains=q.include_domains,
                country=q.country,
            )
            for u in res.urls:
                if u not in urls:
                    urls.append(u)
        urls = urls[: max(1, min(req.max_pages, 8))]
        if not urls:
            return {"pages": []}
        extracted = await router.extract(urls, format="markdown")

    pages = []
    for item in _items(extracted):
        url = item.get("url")
        text = item.get("content") or item.get("markdown") or item.get("text") or ""
        if url and text:
            pages.append({"url": url, "markdown": text})
    # Never log page content or queries; return only.
    return {"pages": pages}
