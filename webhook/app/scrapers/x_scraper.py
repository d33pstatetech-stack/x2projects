import requests
from bs4 import BeautifulSoup
import time
import random
from typing import Dict, List
from app.models.schemas import XPostData, LinkData

def scrape_x_post(url: str, cookies: Dict[str, str]) -> XPostData:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    }
    session = requests.Session()
    session.cookies.update(cookies)
    session.headers.update(headers)

    for attempt in range(3):
        try:
            response = session.get(str(url), timeout=30)
            if response.status_code == 429:
                wait = (2 ** attempt) + random.uniform(0, 1)
                time.sleep(wait)
                continue
            response.raise_for_status()
            break
        except requests.RequestException as e:
            if attempt == 2:
                raise Exception(f"Failed to scrape X post after 3 attempts: {e}")
            time.sleep(2 ** attempt)

    soup = BeautifulSoup(response.text, "html.parser")

    author_elem = soup.select_one('[data-testid="User-Name"]')
    author = author_elem.get_text(strip=True) if author_elem else "Unknown"
    parts = author.split("\n")
    author_name = parts[0] if parts else author
    author_handle = parts[1].strip() if len(parts) > 1 else ""

    text_elem = soup.select_one('[data-testid="tweetText"]')
    text = text_elem.get_text(strip=True) if text_elem else ""

    links = []
    for a in soup.select('a[href]'):
        href = a.get("href", "")
        if href.startswith("/"):
            href = f"https://x.com{href}"
        if "github.com" in href:
            links.append(LinkData(
                url=href,
                text=a.get_text(strip=True),
                is_github=True
            ))

    return XPostData(
        author=author_name,
        author_handle=author_handle,
        text=text,
        links=links
    )
