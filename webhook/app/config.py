from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    x_auth_token: Optional[str] = None
    x_cf_clearance: Optional[str] = None
    deepwiki_base_url: str = "https://deepwiki.com"
    hugo_content_path: str = "../hugo-site/content/projects"
    hugo_site_url: str = "https://yourusername.github.io"
    webhook_host: str = "0.0.0.0"
    webhook_port: int = 8000
    log_level: str = "INFO"

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
