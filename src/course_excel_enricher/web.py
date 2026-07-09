from html.parser import HTMLParser
from concurrent.futures import ThreadPoolExecutor, as_completed
from hashlib import sha256
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class VisibleTextParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._ignored_tags: list[str] = []
        self._chunks: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in {"script", "style", "noscript", "svg"}:
            self._ignored_tags.append(tag)
        if tag in {"p", "div", "section", "article", "li", "tr", "br", "h1", "h2", "h3"}:
            self._chunks.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if self._ignored_tags and self._ignored_tags[-1] == tag:
            self._ignored_tags.pop()
        if tag in {"p", "div", "section", "article", "li", "tr", "h1", "h2", "h3"}:
            self._chunks.append("\n")

    def handle_data(self, data: str) -> None:
        if self._ignored_tags:
            return
        text = " ".join(data.split())
        if text:
            self._chunks.append(text)

    def get_text(self) -> str:
        lines = []
        current_line: list[str] = []
        for chunk in self._chunks:
            if chunk == "\n":
                if current_line:
                    lines.append(" ".join(current_line).strip())
                    current_line = []
            else:
                current_line.append(chunk)
        if current_line:
            lines.append(" ".join(current_line).strip())

        cleaned_lines: list[str] = []
        previous = ""
        for line in lines:
            if line and line != previous:
                cleaned_lines.append(line)
                previous = line
        return "\n".join(cleaned_lines)


def html_to_text(html: str) -> str:
    parser = VisibleTextParser()
    parser.feed(html)
    return parser.get_text()


def fetch_url_text(
    url: str, timeout: float = 15.0, cache_dir: Path | None = None
) -> str:
    if cache_dir is not None:
        cache_path = _cache_path(cache_dir, url)
        if cache_path.exists():
            return cache_path.read_text(encoding="utf-8")

    request = Request(
        url,
        headers={
            "User-Agent": (
                "Mozilla/5.0 course-excel-enricher/0.1 "
                "(compatible; official-page-data-extraction)"
            )
        },
    )
    try:
        with urlopen(request, timeout=timeout) as response:
            content_type = response.headers.get("Content-Type", "")
            charset = response.headers.get_content_charset() or "utf-8"
            body = response.read()
    except (HTTPError, URLError, TimeoutError, ValueError, OSError) as error:
        raise RuntimeError(f"Failed to fetch {url}: {error}") from error

    if "html" not in content_type.lower() and content_type:
        text = body.decode(charset, errors="ignore")
    else:
        text = html_to_text(body.decode(charset, errors="ignore"))

    if cache_dir is not None:
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        cache_path.write_text(text, encoding="utf-8")

    return text


def fetch_many_url_texts(
    urls: list[str],
    *,
    timeout: float = 15.0,
    cache_dir: Path | None = None,
    max_workers: int = 8,
) -> dict[str, str]:
    unique_urls = sorted({url for url in urls if url.startswith(("http://", "https://"))})
    if not unique_urls:
        return {}

    workers = max(1, min(max_workers, len(unique_urls)))
    results: dict[str, str] = {}
    with ThreadPoolExecutor(max_workers=workers) as executor:
        future_by_url = {
            executor.submit(fetch_url_text, url, timeout, cache_dir): url
            for url in unique_urls
        }
        for future in as_completed(future_by_url):
            url = future_by_url[future]
            try:
                results[url] = future.result()
            except RuntimeError:
                continue
    return results


def _cache_path(cache_dir: Path, url: str) -> Path:
    digest = sha256(url.encode("utf-8")).hexdigest()
    return cache_dir / f"{digest}.txt"
