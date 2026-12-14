"""Public-web research helpers. Search is opt-in and limited to public pages."""
from urllib.parse import urlparse
import ipaddress
import socket
import requests
from bs4 import BeautifulSoup

USER_AGENT = "BILIZ-Research/1.0 (+local research tool)"
TIMEOUT = 12
MAX_PAGE_CHARS = 18000

def _is_public_host(hostname):
    if not hostname:
        return False
    try:
        infos = socket.getaddrinfo(hostname, None)
        for info in infos:
            ip = ipaddress.ip_address(info[4][0])
            if not ip.is_global:
                return False
        return True
    except (ValueError, OSError):
        return False

def validate_public_url(url):
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname:
        raise ValueError("Only HTTPS public URLs are accepted.")
    if parsed.username or parsed.password:
        raise ValueError("URLs containing credentials are not accepted.")
    if not _is_public_host(parsed.hostname):
        raise ValueError("The URL does not resolve to a public internet host.")
    return url

def search_public_web(query, max_results=6):
    """Search public web results using the DDGS package; no account key required."""
    query = query.strip()
    if not query:
        raise ValueError("Enter a research query.")
    try:
        from ddgs import DDGS
    except ImportError as exc:
        raise RuntimeError("Install dependencies with: pip install -r requirements.txt") from exc
    results = []
    with DDGS() as ddgs:
        for item in ddgs.text(query, max_results=max(1, min(int(max_results), 10))):
            url = item.get("href") or item.get("url") or ""
            if not url.startswith("https://"):
                continue
            results.append({
                "title": item.get("title") or "Untitled result",
                "url": url,
                "snippet": item.get("body") or item.get("snippet") or "",
                "publisher": urlparse(url).hostname or ""
            })
    return results

def fetch_public_page(url):
    validate_public_url(url)
    response = requests.get(
        url, headers={"User-Agent": USER_AGENT}, timeout=TIMEOUT,
        allow_redirects=False, stream=True
    )
    try:
        if 300 <= response.status_code < 400:
            raise ValueError("Redirected pages are not imported automatically. Open and review the final HTTPS URL yourself.")
        response.raise_for_status()
        content_type = response.headers.get("content-type", "").lower()
        if "text/html" not in content_type and "text/plain" not in content_type:
            raise ValueError("Only public HTML or plain-text pages are supported.")
        chunks = []
        size = 0
        for chunk in response.iter_content(chunk_size=8192, decode_unicode=True):
            if not chunk:
                continue
            if isinstance(chunk, bytes):
                chunk = chunk.decode(response.encoding or "utf-8", errors="replace")
            size += len(chunk)
            chunks.append(chunk)
            if size >= 1_500_000:
                break
        raw = "".join(chunks)
    finally:
        response.close()
    soup = BeautifulSoup(raw, "html.parser")
    for node in soup(["script", "style", "nav", "footer", "header", "noscript", "svg"]):
        node.decompose()
    title = soup.title.get_text(" ", strip=True) if soup.title else url
    text = soup.get_text(" ", strip=True)
    return {"title": title[:300], "url": response.url,
            "content": text[:MAX_PAGE_CHARS],
            "publisher": urlparse(response.url).hostname or ""}
