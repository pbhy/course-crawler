import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


SOURCE_TYPE_BY_KEY = {
    "tuition": "school_tuition",
    "english": "school_english_requirements",
    "academic": "school_academic_requirements",
    "admission": "school_academic_requirements",
    "deadlines": "school_application_deadlines",
    "deadline": "school_application_deadlines",
    "intake": "school_intake_dates",
    "important_dates": "school_application_deadlines",
}


@dataclass(frozen=True)
class SchoolSourcePage:
    url: str
    source_type: str


def load_school_sources(path: Path | None) -> dict[str, list[SchoolSourcePage]]:
    if path is None:
        return {}

    with path.open("r", encoding="utf-8") as source_file:
        raw = json.load(source_file)

    if not isinstance(raw, dict):
        raise ValueError("School sources JSON must be an object keyed by school name.")

    return {
        school_name: _parse_school_pages(value)
        for school_name, value in raw.items()
    }


def _parse_school_pages(raw_pages: Any) -> list[SchoolSourcePage]:
    pages: list[SchoolSourcePage] = []

    if isinstance(raw_pages, list):
        for item in raw_pages:
            if isinstance(item, str):
                pages.append(SchoolSourcePage(item, "school_page"))
            elif isinstance(item, dict):
                url = str(item.get("url", "")).strip()
                source_type = str(item.get("source_type", "school_page")).strip()
                if url:
                    pages.append(SchoolSourcePage(url, source_type))
        return pages

    if isinstance(raw_pages, dict):
        for key, urls in raw_pages.items():
            source_type = SOURCE_TYPE_BY_KEY.get(str(key).lower(), f"school_{key}")
            if isinstance(urls, str):
                urls = [urls]
            if not isinstance(urls, list):
                continue
            for url in urls:
                url_text = str(url).strip()
                if url_text:
                    pages.append(SchoolSourcePage(url_text, source_type))

    return pages
