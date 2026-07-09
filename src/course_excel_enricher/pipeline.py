from pathlib import Path

from .extractors import extract_course_fields
from .excel_io import read_input_rows, write_output_workbook
from .fields import OUTPUT_COLUMNS
from .models import ExtractedValue
from .school_sources import SchoolSourcePage
from .sources import FieldSource
from .web import fetch_many_url_texts

COPIED_INPUT_FIELDS = [
    "Affiliation School",
    "Course level name",
    "Course Type",
    "Course Name",
]


def build_base_output_row(input_row: dict[str, str]) -> dict[str, str]:
    output_row = {column: "" for column in OUTPUT_COLUMNS}

    for field_name in COPIED_INPUT_FIELDS:
        output_row[field_name] = input_row.get(field_name, "")

    course_name = input_row.get("Course Name", "")
    output_row["Chinese Course Name"] = course_name
    output_row["Display Name"] = course_name
    output_row["Website"] = input_row.get("Course Website", "")

    return output_row


def build_input_field_sources(
    input_row: dict[str, str], output_row_number: int
) -> list[FieldSource]:
    affiliation_school = input_row.get("Affiliation School", "")
    course_name = input_row.get("Course Name", "")
    course_website = input_row.get("Course Website", "")
    source_url = course_website or input_row.get("source_url", "")

    source_fields = [
        *COPIED_INPUT_FIELDS,
        "Chinese Course Name",
        "Display Name",
        "Website",
    ]
    sources: list[FieldSource] = []

    for field_name in source_fields:
        if field_name in {"Chinese Course Name", "Display Name"}:
            field_value = course_name
            extracted_text = course_name
        elif field_name == "Website":
            field_value = course_website
            extracted_text = course_website
        else:
            field_value = input_row.get(field_name, "")
            extracted_text = field_value

        if not field_value:
            continue

        sources.append(
            FieldSource(
                output_row=output_row_number,
                affiliation_school=affiliation_school,
                course_name=course_name,
                course_website=course_website,
                field_name=field_name,
                field_value=field_value,
                source_url=source_url,
                source_type="input_excel",
                extracted_text=extracted_text,
            )
        )

    return sources


def apply_extracted_values(
    output_row: dict[str, str],
    input_row: dict[str, str],
    extracted_values: list[ExtractedValue],
    output_row_number: int,
) -> list[FieldSource]:
    field_sources: list[FieldSource] = []
    affiliation_school = input_row.get("Affiliation School", "")
    course_name = input_row.get("Course Name", "")
    course_website = input_row.get("Course Website", "")

    for extracted in extracted_values:
        if extracted.field_name not in output_row:
            continue
        if output_row.get(extracted.field_name):
            continue
        if not extracted.value:
            continue

        output_row[extracted.field_name] = extracted.value
        field_sources.append(
            FieldSource(
                output_row=output_row_number,
                affiliation_school=affiliation_school,
                course_name=course_name,
                course_website=course_website,
                field_name=extracted.field_name,
                field_value=extracted.value,
                source_url=extracted.source_url,
                source_type=extracted.source_type,
                extracted_text=extracted.extracted_text,
            )
        )

    return field_sources


def course_page_url(input_row: dict[str, str]) -> str:
    course_url = input_row.get("Course Website", "")
    if not course_url.lower().startswith(("http://", "https://")):
        return ""
    return course_url


def extract_from_course_page_text(
    input_row: dict[str, str], page_text_by_url: dict[str, str]
) -> list[ExtractedValue]:
    course_url = course_page_url(input_row)
    if not course_url or course_url not in page_text_by_url:
        return []

    return extract_course_fields(page_text_by_url[course_url], course_url, "course_page")


def extract_school_source_values(
    school_sources: dict[str, list[SchoolSourcePage]],
    page_text_by_url: dict[str, str],
) -> dict[str, list[ExtractedValue]]:
    values_by_school: dict[str, list[ExtractedValue]] = {}
    for school_name, pages in school_sources.items():
        values: list[ExtractedValue] = []
        for page in pages:
            page_text = page_text_by_url.get(page.url)
            if not page_text:
                continue
            values.extend(extract_course_fields(page_text, page.url, page.source_type))
        values_by_school[school_name] = values
    return values_by_school


def enrich_workbook(
    input_path: Path,
    output_path: Path,
    *,
    fetch_web: bool = True,
    timeout: float = 15.0,
    school_sources: dict[str, list[SchoolSourcePage]] | None = None,
    cache_dir: Path | None = None,
    max_workers: int = 8,
) -> tuple[int, int]:
    input_rows = read_input_rows(input_path)
    output_rows: list[dict[str, str]] = []
    field_sources: list[FieldSource] = []
    school_sources = school_sources or {}

    page_text_by_url: dict[str, str] = {}
    school_values_by_name: dict[str, list[ExtractedValue]] = {}
    if fetch_web:
        urls = [course_page_url(row) for row in input_rows]
        for pages in school_sources.values():
            urls.extend(page.url for page in pages)
        page_text_by_url = fetch_many_url_texts(
            urls,
            timeout=timeout,
            cache_dir=cache_dir,
            max_workers=max_workers,
        )
        school_values_by_name = extract_school_source_values(
            school_sources, page_text_by_url
        )

    for index, input_row in enumerate(input_rows, start=2):
        output_row = build_base_output_row(input_row)
        if fetch_web:
            extracted_values = extract_from_course_page_text(input_row, page_text_by_url)
            field_sources.extend(
                apply_extracted_values(output_row, input_row, extracted_values, index)
            )
            school_values = school_values_by_name.get(
                input_row.get("Affiliation School", ""), []
            )
            field_sources.extend(
                apply_extracted_values(output_row, input_row, school_values, index)
            )
        output_rows.append(output_row)
        field_sources.extend(build_input_field_sources(input_row, index))

    write_output_workbook(output_path, output_rows, field_sources)
    return len(output_rows), len(field_sources)


def default_output_path(input_path: Path, output_dir: Path) -> Path:
    return output_dir / f"{input_path.stem}_completed.xlsx"
