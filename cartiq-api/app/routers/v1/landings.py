"""AI-generated landing page content pipeline."""

import logging
from pathlib import Path

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from agents.agent_factory import create_shopping_agent

router = APIRouter(prefix="/seo", tags=["seo"])
logger = logging.getLogger(__name__)

ASTRO_CONTENT_DIR = Path("../cartiq-astro/src/content/landings")


class GenerateLandingRequest(BaseModel):
    topic: str
    target_keywords: list[str]


class GenerateLandingResponse(BaseModel):
    slug: str
    file_path: str
    message: str


@router.post("/generate-landing", response_model=GenerateLandingResponse)
async def generate_landing(req: GenerateLandingRequest):
    """Generate a buying guide landing page using the Claude agent."""
    import re
    from datetime import datetime, timezone

    slug = re.sub(r"[^a-z0-9]+", "-", req.topic.lower()).strip("-")[:80]

    prompt = f"""Write a comprehensive buying guide about: {req.topic}

Target keywords: {", ".join(req.target_keywords)}

Format as a Markdown article with frontmatter. Use this exact structure:

---
title: "{req.topic}: A Complete Buyer's Guide"
description: "Compare the best {req.topic}. Expert reviews, price comparisons, and buying tips. Find the perfect {req.topic} for your needs."
target_keywords:
{chr(10).join(f'  - "{kw}"' for kw in req.target_keywords)}
products: []
published_at: {datetime.now(timezone.utc).strftime("%Y-%m-%d")}
---

## Introduction
(2-3 paragraphs explaining why {req.topic} matters)

## What to Look For When Buying {req.topic}
(4-6 key factors with bullet points)

## Top Picks by Category
(3-5 categories with recommendations)

## Price Comparison
(Markdown table comparing price ranges)

## How to Use CartIQ to Find the Best {req.topic}
(Practical AI search query examples readers can try)

Write naturally, avoid AI-sounding language. Be helpful and specific. Include practical search queries for CartIQ.
"""

    try:
        options = create_shopping_agent(session_id=f"landing-{slug}")
        from claude_agent_sdk import query as run_query
        from claude_agent_sdk.types import AssistantMessage, ResultMessage

        result_text = ""
        async for message in run_query(prompt=prompt, options=options):
            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if hasattr(block, "text"):
                        result_text += block.text
            elif isinstance(message, ResultMessage):
                result_text = str(message) if not result_text else result_text

        # Extract just the markdown content between --- markers
        parts = result_text.split("---", 2)
        if len(parts) >= 3:
            markdown_content = "---" + parts[1] + "---" + parts[2]
        else:
            markdown_content = result_text

        ASTRO_CONTENT_DIR.mkdir(parents=True, exist_ok=True)
        file_path = ASTRO_CONTENT_DIR / f"{slug}.md"
        file_path.write_text(markdown_content)

        return GenerateLandingResponse(
            slug=slug,
            file_path=str(file_path),
            message=f"Landing page generated: {slug}",
        )

    except Exception as e:
        logger.error("Failed to generate landing page: %s", e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate landing page: {str(e)}",
        )
