import logging
from datetime import datetime
from utils import http, parser


async def worker(name, client, queue, results, lock):
    logging.info(f"[{name}] Started!")
    while True:
        task = await queue.get()

        if task is None: # checking for the sentinel
            logging.info(f"[{name}] Nothing to do. I'm free!")
            queue.task_done()
            break # exit the while loop

        try:
            idx, category, link_text, url = task
            logging.info(f"[{name}] Working on category nr.{idx+1}: {url}")
            bs = await http.fetch_html(client, url)
            if bs:
                sublinks = parser.Parser.parse_sublinks(bs)
                logging.info(f"[{name}] Parsed {len(sublinks)} sublinks for category nr.{idx+1}: {url}")
                async with lock:
                    for sub in sublinks:
                        results.append({
                            "category": category,
                            "subcategory": link_text,
                            "subcategory_url": url,
                            "title": sub['title'],
                            "desc": sub['desc'],
                            "href": sub['href']
                        })
        except Exception as e:
            logging.error(f"[{name}] error processing {url}")
        finally:
            queue.task_done()
    logging.info(f"[{name}] Finished!")
