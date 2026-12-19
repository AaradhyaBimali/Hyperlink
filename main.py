"""Extract hyperlinks from a website using BFS or DFS."""
import os
import ssl
from collections import deque
from html.parser import HTMLParser
from urllib.parse import urljoin, urldefrag, urlparse
from urllib.request import Request, urlopen


def make_ssl_context():
    """Return a TLS context that can verify certificates on this machine.

    Some Python installs (including the one in this project's virtualenv) do
    not ship a CA bundle, so the default context trusts nothing and every
    https:// request fails with CERTIFICATE_VERIFY_FAILED. Load the operating
    system's root certificates when that happens instead of disabling
    verification.
    """
    context = ssl.create_default_context()
    if context.get_ca_certs():
        return context

    candidates = [
        os.environ.get("SSL_CERT_FILE"),
        "/etc/ssl/cert.pem",                    # macOS
        "/etc/ssl/certs/ca-certificates.crt",   # Debian / Ubuntu
        "/etc/pki/tls/certs/ca-bundle.crt",     # Fedora / RHEL
    ]
    for path in candidates:
        if path and os.path.isfile(path):
            try:
                return ssl.create_default_context(cafile=path)
            except (OSError, ssl.SSLError):
                continue

    try:  # certifi is a common fallback when the OS bundle is unavailable
        import certifi

        return ssl.create_default_context(cafile=certifi.where())
    except (ImportError, OSError, ssl.SSLError):
        return context


SSL_CONTEXT = make_ssl_context()


class LinkParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        href = dict(attrs).get("href")
        if tag == "a" and href:
            self.links.append(href)


def get_links(url):
    """Return every http/https link on one page as an absolute URL."""
    request = Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; StudentCrawler/1.0)",
            "Accept": "text/html,application/xhtml+xml",
        },
    )
    with urlopen(request, timeout=10, context=SSL_CONTEXT) as response:
        content_type = response.headers.get("Content-Type", "").lower()
        if content_type and not any(
            kind in content_type for kind in ("text/html", "application/xhtml+xml")
        ):
            return []
        charset = response.headers.get_content_charset() or "utf-8"
        html = response.read().decode(charset, errors="ignore")
        base = response.geturl()

    parser = LinkParser()
    parser.feed(html)
    links = []
    seen = set()
    for href in parser.links:
        try:
            full = urldefrag(urljoin(base, href)).url
        except ValueError:
            continue
        if urlparse(full).scheme in ("http", "https") and full not in seen:
            seen.add(full)
            links.append(full)
    return links


def crawl(start, method="bfs", max_pages=20, max_depth=2):
    """BFS takes the oldest page (queue); DFS takes the newest (stack)."""
    use_dfs = method == "dfs"
    frontier = deque([(start, 0)])
    visited, found, errors = [], {}, []  # found is a dict to keep order
    queued = {start}
    domain = urlparse(start).netloc

    while frontier and len(visited) < max_pages:
        url, depth = frontier.pop() if use_dfs else frontier.popleft()
        if url in visited:
            continue
        visited.append(url)

        try:
            links = get_links(url)
        except (OSError, ValueError) as error:
            errors.append(f"{url}: {error}")
            continue
        found.update(dict.fromkeys(links))  # keep ALL links found

        if depth < max_depth:
            # Reverse for DFS so the first link on the page is explored first.
            for link in reversed(links) if use_dfs else links:
                # Only follow pages on the same website, and never queue twice.
                if urlparse(link).netloc == domain and link not in queued:
                    queued.add(link)
                    frontier.append((link, depth + 1))

    return {"visited": visited, "links": list(found), "errors": errors}


if __name__ == "__main__":
    start = input("Enter URL (with https://): ").strip()
    for method in ("bfs", "dfs"):
        result = crawl(start, method)
        print(f"\n--- {method.upper()}: {len(result['links'])} links ---")
        print("\n".join(result["links"] + result["errors"]))
