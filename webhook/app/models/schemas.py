from pydantic import BaseModel, HttpUrl
from typing import List, Optional
from datetime import datetime

class XCookies(BaseModel):
    auth_token: str
    cf_clearance: str

class LinkData(BaseModel):
    url: HttpUrl
    text: str
    is_github: bool = False
    deepwiki_url: Optional[HttpUrl] = None

class XPostData(BaseModel):
    author: str
    author_handle: str
    text: str
    timestamp: Optional[datetime] = None
    links: List[LinkData] = []

class DeepWikiSummary(BaseModel):
    repo_url: HttpUrl
    repo_name: str
    description: str
    readme_excerpt: str
    language: Optional[str] = None
    stars: Optional[int] = None
    topics: List[str] = []

class WebhookPayload(BaseModel):
    url: HttpUrl
    cookies: XCookies
