import httpx
from typing import Optional
import trafilatura


async def fetch_url(url: str, timeout: int = 30) -> Optional[str]:
    "Fetch raw HTML from url"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    try:
        async with httpx.AsyncClient(headers=headers, follow_redirects=True) as client:
            response = await client.get(url, timeout=timeout)
            response.raise_for_status()
            return response.text
    except Exception:
        return None


def extract_content(html: str) -> str:
    """Extract clean text from HMTL using trafilatura"""
    result = trafilatura.extract(
        html, include_comments=False, include_tables=True, output_format="txt"
    )
    return result or ""


async def fetch_and_extract(url: str, max_length: int = 4000) -> str:
    """Fetch url and extract content, with length limit"""
    html = await fetch_url(url)
    if not html:
        return ""
    content = extract_content(html)
    if len(content) > max_length:
        return content[:max_length]
    return content
