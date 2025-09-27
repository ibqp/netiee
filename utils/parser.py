import re
import logging
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from config.settings import BASE_URL

class Parser:
    @staticmethod
    def clean_text(text:str) -> str:
        return re.sub(r"\(\d+\)", "", text).strip()

    @staticmethod
    def generate_url(base_url:str, relative_url:str) -> str:
        url = urljoin(base_url, relative_url)
        logging.debug(f"Generated URL from relative URL: {url}")
        return url

    @classmethod
    def parse_root_page(cls, bs:BeautifulSoup) -> list[tuple[str, str, str]]:
        root_links = bs.find_all("div", {"class": "link-wrapper"}) #ARI, HARIDUS JA KULTUUR etc..
        root_trees = bs.find_all("div", {"class": "root-tree"}) # Arhitekturiburood, Sisekujundus etc..

        if len(root_links) != len(root_trees):
            logging.error("Mismatch between root_links and root_trees")
            return []

        results = []
        for root_link, root_tree in zip(root_links, root_trees):
            root_text = cls.clean_text(root_link.find("a").get_text().upper())
            for a in root_tree.find_all("a"):
                href = a.get("href")
                url = cls.generate_url(base_url=BASE_URL, relative_url=href)
                text = cls.clean_text(a.get_text().upper())
                results.append((root_text, text, url))
        return results

    @classmethod
    def parse_sublinks(cls, bs:BeautifulSoup) -> list[dict]:
        sublinks = []
        for sublink in bs.find_all("div", {"class": "link-wrapper"}):
            a = sublink.find("a")
            if not a:
                continue

            href = a.get("href")
            title = a.find("span", {"class": "link-title"})
            desc = a.find("span", {"class": "link-desc"})

            sublinks.append({
                "href": href,
                "title": title.get_text().upper() if title else "NO TITLE",
                "desc": desc.get_text().upper() if desc else "NO DESCRIPTION",
            })
        return sublinks