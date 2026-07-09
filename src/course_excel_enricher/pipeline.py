from pathlib import Path

from .excel_io import read_input_rows, write_output_workbook
from .fields import OUTPUT_COLUMNS
from .sources import FieldSource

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


def enrich_workbook(input_path: Path, output_path: Path) -> tuple[int, int]:
    input_rows = read_input_rows(input_path)
    output_rows: list[dict[str, str]] = []
    field_sources: list[FieldSource] = []

    for index, input_row in enumerate(input_rows, start=2):
        output_row = build_base_output_row(input_row)
        output_rows.append(output_row)
        field_sources.extend(build_input_field_sources(input_row, index))

    write_output_workbook(output_path, output_rows, field_sources)
    return len(output_rows), len(field_sources)


def default_output_path(input_path: Path, output_dir: Path) -> Path:
    return output_dir / f"{input_path.stem}_completed.xlsx"
