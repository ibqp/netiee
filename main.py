import httpx
import asyncio
from utils import logger, http, parser, queue, storage
from config.settings import START_URL, MAX_CONCURRENCY, HEADERS, TIMEOUT

log = logger.setup_logger()

async def main():
    results = []
    lock = asyncio.Lock()
    task_queue = asyncio.Queue()

    async with httpx.AsyncClient(headers=HEADERS, timeout=TIMEOUT) as client:
        # Get categories
        bs = await http.fetch_html(client, START_URL)
        if not bs:
            return
        categories = parser.Parser.parse_root_page(bs)
        log.info(f"Gathered {len(categories)} categories!")

        # Put parsed categories into queue
        for idx, (cat, text, url) in enumerate(categories):
            await task_queue.put((idx, cat, text, url))
        log.info(f"Added {task_queue.qsize()} tasks into queue!")

        # Sentinels
        for _ in range(MAX_CONCURRENCY):
            await task_queue.put(None)

        # Create workers
        workers = [
            asyncio.create_task(queue.worker(f"Worker-{i+1}", client, task_queue, results, lock))
            for i in range(MAX_CONCURRENCY)
        ]

        await asyncio.gather(*workers)

    storage.save_json("data/results.json", results)
    storage.save_csv("data/results.csv", results)

if __name__ == "__main__":
    asyncio.run(main())
