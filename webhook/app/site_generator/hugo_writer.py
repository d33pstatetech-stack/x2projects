import os
from datetime import datetime
from typing import List
from app.models.schemas import XPostData, DeepWikiSummary

def write_multiple_entries(content_path: str, x_post: XPostData, summaries: List[DeepWikiSummary]) -> List[str]:
    written = []
    timestamp = datetime.now().strftime("%Y-%m-%d-%H%M%S")

    for summary in summaries:
        filename = f"{timestamp}-{summary.repo_name}.md"
        filepath = os.path.join(content_path, filename)

        content = f"""---
title: "{summary.repo_name}"
date: {datetime.now().isoformat()}
author: "{x_post.author_handle}"
source_post: "{x_post.author}: {x_post.text[:100]}..."
repo_url: "{summary.repo_url}"
language: "{summary.language or 'Unknown'}"
topics: {summary.topics}
---

# {summary.repo_name}

## Description
{summary.description}

## README Excerpt
{summary.readme_excerpt}

## Source
This project was shared by [@{x_post.author_handle}](https://x.com/{x_post.author_handle}) on X.
"""
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        written.append(filename)

    return written
