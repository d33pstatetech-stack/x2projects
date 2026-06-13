from typing import List
from app.models.schemas import LinkData

def extract_links(x_post) -> List[LinkData]:
    github_links = []
    for link in x_post.links:
        if link.is_github:
            url_str = str(link.url)
            deepwiki_url = url_str.replace("github.com", "deepwiki.com")
            github_links.append(LinkData(
                url=link.url,
                text=link.text,
                is_github=True,
                deepwiki_url=deepwiki_url
            ))
    return github_links
