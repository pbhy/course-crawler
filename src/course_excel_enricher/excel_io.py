from pathlib import Path
from typing import Iterable

from openpyxl import Workbook, load_workbook

from .fields import FIELD_SOURCE_COLUMNS, OUTPUT_COLUMNS
from .sources import FieldSource


def read_input_rows(path: Path) -> list[dict[str, str]]:
    workbook = load_workbook(path, data_only=True)
    worksheet = workbook.active
    headers = [
        str(cell.value).strip() if cell.value is not None else ""
        for cell in next(worksheet.iter_rows(min_row=1, max_row=1))
    ]

    rows: list[dict[str, str]] = []
    for excel_row in worksheet.iter_rows(min_row=2, values_only=True):
        if all(value is None or str(value).strip() == "" for value in excel_row):
            continue

        row: dict[str, str] = {}
        for index, header in enumerate(headers):
            if not header:
                continue
            value = excel_row[index] if index < len(excel_row) else None
            row[header] = "" if value is None else str(value).strip()
        rows.append(row)

    return rows


def write_output_workbook(
    path: Path,
    course_rows: Iterable[dict[str, str]],
    field_sources: Iterable[FieldSource],
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    workbook = Workbook()
    courses_sheet = workbook.active
    courses_sheet.title = "Courses"
    courses_sheet.append(OUTPUT_COLUMNS)

    for row in course_rows:
        courses_sheet.append([row.get(column, "") for column in OUTPUT_COLUMNS])

    sources_sheet = workbook.create_sheet("Field Sources")
    sources_sheet.append(FIELD_SOURCE_COLUMNS)
    for source in field_sources:
        sources_sheet.append(source.as_row())

    workbook.save(path)
