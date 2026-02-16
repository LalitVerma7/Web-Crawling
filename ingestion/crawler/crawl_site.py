from ingestion.crawler.url_manager import URLManager
from ingestion.crawler.robots_handler import RobotsHandler
import requests
from urllib.parse import urlparse
import time


SEED_URLS = [
    "https://gjust.ac.in"
]


def crawl_site(max_pages: int = 500) -> list[str]:
    domain = urlparse(SEED_URLS[0]).netloc
    url_manager = URLManager(domain)
    robots = RobotsHandler()

    # Add seed URLs only if fresh crawl
    if not url_manager.has_next():
        for url in SEED_URLS:
            url_manager.add_url(url)

    collected = []
    processed_count = 0

    while url_manager.has_next():

        if processed_count >= max_pages:
            print(f"\nReached max limit of {max_pages} pages.")
            break

        url = url_manager.get_next()

        if not robots.allowed(url):
            continue

        try:
            response = requests.get(url, timeout=15)
            if response.status_code != 200:
                continue

            content_type = response.headers.get("content-type", "").lower()

            print(f"Crawling ({processed_count+1}/{max_pages}): {url}")

            # HTML
            if "text/html" in content_type:
                url_manager.extract_links(response.text, base_url=url)
                collected.append(url)
                processed_count += 1

            # PDF
            elif "application/pdf" in content_type or url.lower().endswith(".pdf"):
                collected.append(url)
                processed_count += 1

            # Save state every 20 pages
            if processed_count % 20 == 0:
                url_manager.save_state()

            # Be polite
            time.sleep(0.5)

        except Exception as e:
            print(f"Error crawling {url}: {e}")
            continue

    # Final state save
    url_manager.save_state()

    if not url_manager.has_next():
        print("\nCrawl Complete: Entire Website Crawled.")
    else:
        print("\nCrawl Complete: Max page limit reached.")

    print(f"Total Pages Crawled This Run: {processed_count}")

    return collected
