INPUT_COLUMNS = [
    "Affiliation School",
    "Course level name",
    "Course Type",
    "Course Name",
    "Course Website",
    "source_url",
    "raw_level",
    "url_status",
    "name_quality_flag",
]

ENGLISH_GRADE_FIELDS = [
    "Type",
    "Score",
    "Listening",
    "Speaking",
    "Reading",
    "Writing",
    "Description",
]

ACADEMIC_GRADE_FIELDS = [
    "Region",
    "Type",
    "Score",
    "Description",
]

OUTPUT_COLUMNS = [
    "School ID (System)",
    "Course ID (System)",
    "Reference number",
    "Affiliation School",
    "Campus Name",
    "College Name",
    "Course level name",
    "Course Type",
    "Course Name",
    "Chinese Course Name",
    "Display Name",
    "Intake Month",
    "Intake Description",
    "Application Month",
    "Application Time Description",
    "Course tuition",
    "Course tuition Description",
    "Total Duration (Years)",
    "Duration Description",
    "Direct Entry",
    "Website",
    "Introduction",
    "Core Modules",
    "Admission Criteria",
    "Career Development",
    "Remarks",
]

for index in range(1, 4):
    OUTPUT_COLUMNS.extend(
        f"English Grade {index} {field_name}" for field_name in ENGLISH_GRADE_FIELDS
    )

for index in range(1, 6):
    OUTPUT_COLUMNS.extend(
        f"Academic Grade {index} {field_name}" for field_name in ACADEMIC_GRADE_FIELDS
    )

FIELD_SOURCE_COLUMNS = [
    "Output Row",
    "Affiliation School",
    "Course Name",
    "Course Website",
    "Field Name",
    "Field Value",
    "Source URL",
    "Source Type",
    "Extracted Text",
]
