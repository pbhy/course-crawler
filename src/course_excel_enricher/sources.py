from dataclasses import dataclass


@dataclass(frozen=True)
class FieldSource:
    output_row: int
    affiliation_school: str
    course_name: str
    course_website: str
    field_name: str
    field_value: str
    source_url: str
    source_type: str
    extracted_text: str

    def as_row(self) -> list[str | int]:
        return [
            self.output_row,
            self.affiliation_school,
            self.course_name,
            self.course_website,
            self.field_name,
            self.field_value,
            self.source_url,
            self.source_type,
            self.extracted_text,
        ]
