import logging
from contextlib import asynccontextmanager
from typing import List, Optional

from fastapi import FastAPI, Request, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from pydantic import ValidationError

from app.config import settings
from app.models.schemas import WebhookPayload, XPostData, DeepWikiSummary
from app.scrapers.x_scraper import scrape_x_post
from app.scrapers.deepwiki_scraper import scrape_deepwiki_repo
from app.scrapers.link_extractor import extract_links
from app.site_generator.hugo_writer import write_multiple_entries

logging.basicConfig(
    level=getattr(logging, settings.log_level.upper()),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting x2projects webhook...")
    import os
    os.makedirs(settings.hugo_content_path, exist_ok=True)
    yield
    logger.info("Shutting down x2projects webhook...")

app = FastAPI(
    title="x2projects Webhook",
    description="Receive X posts, extract GitHub links, generate project summaries via DeepWiki, publish to Hugo site",
    version="1.0.0",
    lifespan=lifespan
)

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "x2projects-webhook"}

@app.post("/receive")
async def receive_x_post(
    request: Request,
    background_tasks: BackgroundTasks,
    payload: WebhookPayload
):
    logger.info(f"Received webhook for URL: {payload.url}")
    try:
        cookies = {
            "auth_token": payload.cookies.auth_token,
            "cf_clearance": payload.cookies.cf_clearance
        }
        x_post = await scrape_x_post_async(str(payload.url), cookies)
        github_links = [link for link in x_post.links if link.is_github and link.deepwiki_url]
        logger.info(f"Found {len(github_links)} GitHub links")

        if not github_links:
            return JSONResponse(
                status_code=200,
                content={
                    "status": "processed",
                    "message": "No GitHub links found in post",
                    "links_found": len(x_post.links)
                }
            )

        deepwiki_summaries = []
        for link in github_links:
            summary = await scrape_deepwiki_async(str(link.deepwiki_url))
            if summary:
                deepwiki_summaries.append(summary)

        logger.info(f"Successfully scraped {len(deepwiki_summaries)} DeepWiki pages")

        if deepwiki_summaries:
            background_tasks.add_task(
                write_entries_background,
                x_post,
                deepwiki_summaries
            )

        return JSONResponse(
            status_code=200,
            content={
                "status": "processed",
                "message": f"Found {len(github_links)} GitHub links, scraped {len(deepwiki_summaries)} DeepWiki pages",
                "projects_queued": len(deepwiki_summaries),
                "github_links": [str(l.deepwiki_url) for l in github_links]
            }
        )
    except ValidationError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.exception(f"Error processing webhook: {e}")
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")

async def scrape_x_post_async(url: str, cookies: dict) -> XPostData:
    import asyncio
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, scrape_x_post, url, cookies)

async def scrape_deepwiki_async(url: str) -> Optional[DeepWikiSummary]:
    import asyncio
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, scrape_deepwiki_repo, url)

def write_entries_background(x_post: XPostData, summaries: List[DeepWikiSummary]):
    try:
        written = write_multiple_entries(
            settings.hugo_content_path,
            x_post,
            summaries
        )
        logger.info(f"Background write completed: {len(written)} entries written")
    except Exception as e:
        logger.exception(f"Background write failed: {e}")

@app.post("/test-scrape")
async def test_scrape(payload: WebhookPayload):
    cookies = {
        "auth_token": payload.cookies.auth_token,
        "cf_clearance": payload.cookies.cf_clearance
    }
    x_post = await scrape_x_post_async(str(payload.url), cookies)
    github_links = [link for link in x_post.links if link.is_github]
    return {
        "post": {
            "author": x_post.author,
            "author_handle": x_post.author_handle,
            "text": x_post.text[:200] + "..." if len(x_post.text) > 200 else x_post.text,
            "timestamp": x_post.timestamp.isoformat() if x_post.timestamp else None,
            "total_links": len(x_post.links),
            "github_links": len(github_links)
        },
        "links": [
            {
                "url": str(l.url),
                "text": l.text,
                "is_github": l.is_github,
                "deepwiki_url": str(l.deepwiki_url) if l.deepwiki_url else None
            }
            for l in x_post.links
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.webhook_host,
        port=settings.webhook_port,
        reload=True
    )
