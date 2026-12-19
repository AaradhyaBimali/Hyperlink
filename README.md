# hyperlinkown

A small Flask web app that extracts hyperlinks from a website. It can crawl with
either BFS (oldest page first) or DFS (newest page first), and shows the results
in the browser.

## Files

- `main.py` — link extraction and BFS/DFS crawling logic (standard library).
- `app.py` — Flask routes: the web UI, `main.py` download, and `/crawl` API.
- `website.html` — single-page UI for pasting a URL and choosing BFS or DFS.

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 app.py
```

Then open <http://127.0.0.1:5000/>.

## API

```text
GET /crawl?url=https://example.com&method=bfs
GET /crawl?url=https://example.com&method=dfs
```

The response is JSON with `visited`, `links`, and `errors`. URLs must start with
`http://` or `https://`; otherwise the API returns a `400` error.

## Notes

- Only links on the starting page's domain are followed.
- Crawling is limited to 20 pages and depth 2 by default (see `crawl()` in
  `main.py`).
- `.venv/` and Python bytecode are ignored by Git.
