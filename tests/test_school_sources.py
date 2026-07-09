import json
import tempfile
import unittest
from pathlib import Path

from course_excel_enricher.school_sources import load_school_sources


class SchoolSourceTests(unittest.TestCase):
    def test_loads_nested_school_source_config(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "schools.json"
            path.write_text(
                json.dumps(
                    {
                        "Example University": {
                            "english": ["https://example.edu/english"],
                            "academic": ["https://example.edu/countries"],
                        }
                    }
                ),
                encoding="utf-8",
            )

            sources = load_school_sources(path)

            self.assertEqual(len(sources["Example University"]), 2)
            self.assertEqual(
                sources["Example University"][0].source_type,
                "school_english_requirements",
            )


if __name__ == "__main__":
    unittest.main()
