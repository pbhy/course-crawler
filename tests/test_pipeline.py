import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from openpyxl import Workbook, load_workbook

from course_excel_enricher.pipeline import enrich_workbook
from course_excel_enricher.school_sources import SchoolSourcePage


class PipelineTests(unittest.TestCase):
    def test_enrich_workbook_writes_courses_and_sources(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            input_path = temp_path / "input.xlsx"
            output_path = temp_path / "output.xlsx"

            workbook = Workbook()
            sheet = workbook.active
            sheet.append(
                [
                    "Affiliation School",
                    "Course level name",
                    "Course Type",
                    "Course Name",
                    "Course Website",
                ]
            )
            sheet.append(
                [
                    "Example University",
                    "Bachelor",
                    "Degree",
                    "Bachelor of Computer Science",
                    "https://example.edu/cs",
                ]
            )
            workbook.save(input_path)

            row_count, source_count = enrich_workbook(
                input_path, output_path, fetch_web=False
            )

            self.assertEqual(row_count, 1)
            self.assertGreaterEqual(source_count, 1)

            result = load_workbook(output_path)
            self.assertEqual(result.sheetnames, ["Courses", "Field Sources"])

            courses = result["Courses"]
            headers = [cell.value for cell in courses[1]]
            output = dict(zip(headers, [cell.value for cell in courses[2]]))
            self.assertEqual(output["Affiliation School"], "Example University")
            self.assertEqual(output["Chinese Course Name"], "Bachelor of Computer Science")
            self.assertEqual(output["Display Name"], "Bachelor of Computer Science")
            self.assertEqual(output["Website"], "https://example.edu/cs")

            sources = result["Field Sources"]
            source_headers = [cell.value for cell in sources[1]]
            first_source = dict(zip(source_headers, [cell.value for cell in sources[2]]))
            self.assertEqual(first_source["Source Type"], "input_excel")

    def test_school_sources_fill_missing_fields(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            input_path = temp_path / "input.xlsx"
            output_path = temp_path / "output.xlsx"

            workbook = Workbook()
            sheet = workbook.active
            sheet.append(
                [
                    "Affiliation School",
                    "Course level name",
                    "Course Type",
                    "Course Name",
                    "Course Website",
                ]
            )
            sheet.append(
                [
                    "Example University",
                    "Bachelor",
                    "Degree",
                    "Bachelor of Data Science",
                    "",
                ]
            )
            workbook.save(input_path)

            school_sources = {
                "Example University": [
                    SchoolSourcePage(
                        "https://example.edu/english",
                        "school_english_requirements",
                    )
                ]
            }
            page_text_by_url = {
                "https://example.edu/english": "English requirement: IELTS 6.5 overall."
            }

            with patch(
                "course_excel_enricher.pipeline.fetch_many_url_texts",
                return_value=page_text_by_url,
            ):
                enrich_workbook(
                    input_path,
                    output_path,
                    fetch_web=True,
                    school_sources=school_sources,
                )

            result = load_workbook(output_path)
            courses = result["Courses"]
            headers = [cell.value for cell in courses[1]]
            output = dict(zip(headers, [cell.value for cell in courses[2]]))
            self.assertEqual(output["English Grade 1 Type"], "IELTS")
            self.assertEqual(output["English Grade 1 Score"], "6.5")

            sources = result["Field Sources"]
            source_headers = [cell.value for cell in sources[1]]
            source_rows = [
                dict(zip(source_headers, row))
                for row in sources.iter_rows(min_row=2, values_only=True)
            ]
            self.assertTrue(
                any(
                    row["Source Type"] == "school_english_requirements"
                    for row in source_rows
                )
            )


if __name__ == "__main__":
    unittest.main()
