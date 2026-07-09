from html.parser import HTMLParser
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


def fetch_url_text(url: str, timeout: float = 15.0) -> str:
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
        return body.decode(charset, errors="ignore")
    return html_to_text(body.decode(charset, errors="ignore"))
