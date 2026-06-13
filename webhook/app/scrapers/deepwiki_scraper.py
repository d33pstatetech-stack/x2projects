import requests
from bs4 import BeautifulSoup
from typing import Optional
from app.models.schemas import DeepWikiSummary

def scrape_deepwiki_repo(url: str) -> Optional[DeepWikiSummary]:
    try:
        response = requests.get(str(url), timeout=30)
        if response.status_code != 200:
            return None

        soup = BeautifulSoup(response.text, "html.parser")
        repo_name = url.rstrip("/").split("/")[-1]

        desc_elem = soup.select_one(".repo-description, [data-testid='repo-description']")
        description = desc_elem.get_text(strip=True) if desc_elem else "No description"

        readme_elem = soup.select_one(".markdown-body, .readme, article")
        readme_text = readme_elem.get_text(strip=True)[:500] if readme_elem else ""

        lang_elem = soup.select_one(".repo-language, [data-testid='repo-language']")
        language = lang_elem.get_text(strip=True) if lang_elem else None

        topics = []
        for topic in soup.select(".topic-tag, .repo-topic"):
            topics.append(topic.get_text(strip=True))

        return DeepWikiSummary(
            repo_url=url,
            repo_name=repo_name,
            description=description,
            readme_excerpt=readme_text,
            language=language,
            topics=topics
        )
    except Exception as e:
        print(f"Error scraping DeepWiki {url}: {e}")
        return None
