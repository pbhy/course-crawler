import tempfile
import unittest
from pathlib import Path

from openpyxl import Workbook, load_workbook

from course_excel_enricher.pipeline import enrich_workbook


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

            row_count, source_count = enrich_workbook(input_path, output_path)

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


if __name__ == "__main__":
    unittest.main()
