from dataclasses import dataclass


@dataclass(frozen=True)
class ExtractedValue:
    field_name: str
    value: str
    source_url: str
    source_type: str
    extracted_text: str
