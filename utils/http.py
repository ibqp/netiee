
import httpx
import asyncio
import logging
from bs4 import BeautifulSoup
from config.settings import MAX_CONCURRENCY, REQUEST_DELAY

semaphore = asyncio.Semaphore(MAX_CONCURRENCY)

async def fetch_html(client:httpx.AsyncClient, url:str, max_retries:int=3) -> BeautifulSoup | None:
    retries = max_retries
    while retries > 0:
        async with semaphore:
            try:
                resp = await client.get(url)
                resp.raise_for_status()
                await asyncio.sleep(REQUEST_DELAY)
                return BeautifulSoup(resp.text, "html.parser")

            except httpx.HTTPStatusError as e:
                if e.response.status_code == 429:
                    retry_after = int(e.response.headers.get("Retry-After", REQUEST_DELAY))
                    logging.warning(f"429 Too Many Requests for {url}, retry in {retry_after}s")
                    await asyncio.sleep(retry_after)
                else:
                    logging.error(f"HTTP error {e.response.status_code} for {url}")
                    return None
                retries -= 1

            except httpx.HTTPError as e:
                logging.error(f"Request failed {url}: {e}")
                await asyncio.sleep(REQUEST_DELAY)
                retries -= 1

    logging.error(f"Failed to fetch {url} after {max_retries} attempts")
    return None