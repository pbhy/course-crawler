import unittest

from course_excel_enricher.extractors import extract_course_fields


class ExtractorTests(unittest.TestCase):
    def test_extracts_priority_course_fields(self) -> None:
        text = """
        Program overview
        The Bachelor of Data Science program gives students a strong foundation in computing, statistics, and applied project work.
        Intakes: September and January
        Application deadline: October 1 for January entry
        International tuition fees: CAD 45,000 - 60,000 per year
        Duration: 16 months full-time
        English language requirement: IELTS 6.5 overall with listening 7.0, speaking 6.0, reading 7.0 and writing 6.0. TOEFL 90.
        """

        values = {
            value.field_name: value.value
            for value in extract_course_fields(text, "https://example.edu/course")
        }

        self.assertEqual(values["Intake Month"], "1,9")
        self.assertEqual(values["Application Month"], "10")
        self.assertEqual(values["Course tuition"], "45000")
        self.assertEqual(values["Total Duration (Years)"], "1.33")
        self.assertTrue(values["Introduction"].startswith("The Bachelor of Data Science"))
        self.assertEqual(values["English Grade 1 Type"], "IELTS")
        self.assertEqual(values["English Grade 1 Score"], "6.5")
        self.assertEqual(values["English Grade 1 Listening"], "7.0")
        self.assertEqual(values["English Grade 2 Type"], "TOEFL")
        self.assertEqual(values["English Grade 2 Score"], "90")

    def test_skips_vague_deadlines(self) -> None:
        text = "Application deadlines vary by program. Intake: Fall."
        values = {
            value.field_name: value.value
            for value in extract_course_fields(text, "https://example.edu/course")
        }

        self.assertNotIn("Application Month", values)
        self.assertNotIn("Application Time Description", values)
        self.assertEqual(values["Intake Month"], "9")


if __name__ == "__main__":
    unittest.main()
