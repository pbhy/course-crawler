import re

from .models import ExtractedValue

MONTH_ALIASES = {
    "january": "1",
    "jan": "1",
    "winter": "1",
    "february": "2",
    "feb": "2",
    "march": "3",
    "mar": "3",
    "april": "4",
    "apr": "4",
    "may": "5",
    "spring": "5",
    "summer": "5",
    "june": "6",
    "jun": "6",
    "july": "7",
    "jul": "7",
    "august": "8",
    "aug": "8",
    "september": "9",
    "sept": "9",
    "sep": "9",
    "fall": "9",
    "autumn": "9",
    "october": "10",
    "oct": "10",
    "november": "11",
    "nov": "11",
    "december": "12",
    "dec": "12",
}

MONTH_PATTERN = re.compile(
    r"\b("
    + "|".join(sorted((re.escape(key) for key in MONTH_ALIASES), key=len, reverse=True))
    + r")\b",
    re.IGNORECASE,
)

SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+")


ACADEMIC_REGIONS = ["India", "Nepal", "Sri Lanka", "Pakistan", "Bangladesh"]


def extract_course_fields(
    text: str, source_url: str, source_type: str = "course_page"
) -> list[ExtractedValue]:
    lines = _expand_lines(text)
    values: list[ExtractedValue] = []

    values.extend(_extract_intake(lines, source_url, source_type))
    values.extend(_extract_application_deadline(lines, source_url, source_type))
    values.extend(_extract_tuition(lines, source_url, source_type))
    values.extend(_extract_duration(lines, source_url, source_type))
    values.extend(_extract_introduction(lines, source_url, source_type))
    values.extend(_extract_english_grades(lines, source_url, source_type))
    values.extend(_extract_academic_grades(lines, source_url, source_type))

    return values


def _extract_intake(
    lines: list[str], source_url: str, source_type: str
) -> list[ExtractedValue]:
    snippet = _first_relevant_line(
        lines,
        include=("intake", "start date", "entry term", "term", "available"),
        exclude=("deadline", "application"),
    )
    if not snippet:
        return []

    months = _extract_month_numbers(snippet)
    values = [
        ExtractedValue(
            "Intake Description",
            snippet,
            source_url,
            source_type,
            snippet,
        )
    ]
    if months:
        values.insert(
            0,
            ExtractedValue(
                "Intake Month",
                ",".join(months),
                source_url,
                source_type,
                snippet,
            ),
        )
    return values


def _extract_application_deadline(
    lines: list[str], source_url: str, source_type: str
) -> list[ExtractedValue]:
    snippet = _first_relevant_line(
        lines,
        include=("deadline", "apply by", "application due", "applications close"),
        exclude=(),
    )
    if not snippet or _is_vague_deadline(snippet):
        return []

    months = _extract_month_numbers(_deadline_month_text(snippet))
    values = [
        ExtractedValue(
            "Application Time Description",
            snippet,
            source_url,
            source_type,
            snippet,
        )
    ]
    if months:
        values.insert(
            0,
            ExtractedValue(
                "Application Month",
                ",".join(months),
                source_url,
                source_type,
                snippet,
            ),
        )
    return values


def _extract_tuition(
    lines: list[str], source_url: str, source_type: str
) -> list[ExtractedValue]:
    snippet = _first_relevant_line(
        lines,
        include=("tuition", "fees", "fee"),
        exclude=("application fee", "student fees"),
    )
    if not snippet:
        return []

    amount = _extract_lowest_money_amount(snippet)
    if not amount:
        return []

    return [
        ExtractedValue("Course tuition", amount, source_url, source_type, snippet),
        ExtractedValue(
            "Course tuition Description",
            snippet,
            source_url,
            source_type,
            snippet,
        ),
    ]


def _extract_duration(
    lines: list[str], source_url: str, source_type: str
) -> list[ExtractedValue]:
    snippet = _first_relevant_line(
        lines,
        include=("duration", "length", "program length", "time to complete"),
        exclude=(),
    )
    if not snippet:
        return []

    years = _duration_to_years(snippet)
    if not years:
        return []

    return [
        ExtractedValue(
            "Total Duration (Years)",
            years,
            source_url,
            source_type,
            snippet,
        ),
        ExtractedValue(
            "Duration Description",
            snippet,
            source_url,
            source_type,
            snippet,
        ),
    ]


def _extract_introduction(
    lines: list[str], source_url: str, source_type: str
) -> list[ExtractedValue]:
    for line in lines:
        lower = line.lower()
        if len(line) < 80:
            continue
        if any(word in lower for word in ("cookie", "privacy", "deadline", "tuition")):
            continue
        if not any(word in lower for word in ("program", "course", "degree", "students")):
            continue

        sentence = SENTENCE_SPLIT.split(line)[0].strip()
        if sentence and len(sentence) >= 40:
            return [
                ExtractedValue(
                    "Introduction",
                    sentence,
                    source_url,
                    source_type,
                    line,
                )
            ]
    return []


def _extract_english_grades(
    lines: list[str], source_url: str, source_type: str
) -> list[ExtractedValue]:
    joined = " ".join(lines)
    exam_patterns = [
        ("IELTS", re.compile(r"\bIELTS\b.{0,160}?(?:overall\s*)?(\d(?:\.\d)?)", re.I)),
        ("TOEFL", re.compile(r"\bTOEFL\b.{0,160}?(\d{2,3})", re.I)),
        ("PTE", re.compile(r"\bPTE\b.{0,160}?(\d{2,3})", re.I)),
    ]

    results: list[ExtractedValue] = []
    grade_index = 1
    for exam_name, pattern in exam_patterns:
        match = pattern.search(joined)
        if not match or grade_index > 3:
            continue

        snippet = _compact_snippet(joined, match.start(), match.end())
        score = match.group(1)
        band_scores = _extract_band_scores(snippet)
        prefix = f"English Grade {grade_index}"

        field_values = {
            f"{prefix} Type": exam_name,
            f"{prefix} Score": score,
            f"{prefix} Listening": band_scores.get("listening", ""),
            f"{prefix} Speaking": band_scores.get("speaking", ""),
            f"{prefix} Reading": band_scores.get("reading", ""),
            f"{prefix} Writing": band_scores.get("writing", ""),
            f"{prefix} Description": snippet,
        }
        for field_name, value in field_values.items():
            if value:
                results.append(
                    ExtractedValue(
                        field_name,
                        value,
                        source_url,
                        source_type,
                        snippet,
                    )
                )
        grade_index += 1

    return results


def _extract_academic_grades(
    lines: list[str], source_url: str, source_type: str
) -> list[ExtractedValue]:
    results: list[ExtractedValue] = []
    grade_index = 1

    for region in ACADEMIC_REGIONS:
        line = _first_region_line(lines, region)
        if not line or grade_index > 5:
            continue

        prefix = f"Academic Grade {grade_index}"
        score = _extract_academic_score(line)
        credential_type = _extract_academic_type(line)
        field_values = {
            f"{prefix} Region": region,
            f"{prefix} Type": credential_type,
            f"{prefix} Score": score,
            f"{prefix} Description": line,
        }

        for field_name, value in field_values.items():
            if value:
                results.append(
                    ExtractedValue(
                        field_name,
                        value,
                        source_url,
                        source_type,
                        line,
                    )
                )
        grade_index += 1

    return results


def _first_relevant_line(
    lines: list[str], include: tuple[str, ...], exclude: tuple[str, ...]
) -> str:
    for line in lines:
        lower = line.lower()
        if any(token in lower for token in include) and not any(
            token in lower for token in exclude
        ):
            return line
    return ""


def _first_region_line(lines: list[str], region: str) -> str:
    region_lower = region.lower()
    for index, line in enumerate(lines):
        if region_lower not in line.lower():
            continue
        if _looks_like_requirement_line(line):
            return line
        if index + 1 < len(lines):
            combined = f"{line} {lines[index + 1]}"
            if _looks_like_requirement_line(combined):
                return combined
        return line
    return ""


def _looks_like_requirement_line(line: str) -> bool:
    lower = line.lower()
    return any(
        token in lower
        for token in (
            "%",
            "minimum",
            "required",
            "require",
            "certificate",
            "grade",
            "secondary",
            "bachelor",
            "division",
            "gpa",
        )
    )


def _expand_lines(text: str) -> list[str]:
    lines: list[str] = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        pieces = SENTENCE_SPLIT.split(line)
        if len(pieces) > 1:
            lines.extend(piece.strip() for piece in pieces if piece.strip())
        else:
            lines.append(line)
    return lines


def _extract_month_numbers(text: str) -> list[str]:
    months = {
        MONTH_ALIASES[match.group(1).lower().rstrip(".")]
        for match in MONTH_PATTERN.finditer(text)
    }
    return sorted(months, key=int)


def _is_vague_deadline(text: str) -> bool:
    lower = text.lower()
    return any(
        phrase in lower
        for phrase in (
            "deadlines vary",
            "varies by program",
            "vary by program",
            "check with",
            "see program",
        )
    )


def _deadline_month_text(text: str) -> str:
    before_for = re.split(r"\bfor\b", text, maxsplit=1, flags=re.IGNORECASE)[0]
    return before_for or text


def _extract_lowest_money_amount(text: str) -> str:
    money_matches = re.findall(
        r"(?:CAD|C\$|\$)?\s*(\d{1,3}(?:,\d{3})+|\d{4,6})(?:\.\d{2})?",
        text,
        flags=re.IGNORECASE,
    )
    amounts = [int(match.replace(",", "")) for match in money_matches]
    if not amounts:
        return ""
    return str(min(amounts))


def _duration_to_years(text: str) -> str:
    lower = text.lower()
    month_match = re.search(r"(\d+(?:\.\d+)?)\s*months?\b", lower)
    if month_match:
        years = float(month_match.group(1)) / 12
        return _format_years(years)

    year_match = re.search(r"(\d+(?:\.\d+)?)\s*years?\b", lower)
    if year_match:
        return _format_years(float(year_match.group(1)))

    return ""


def _format_years(value: float) -> str:
    rounded = round(value, 2)
    if rounded.is_integer():
        return str(int(rounded))
    return f"{rounded:.2f}".rstrip("0").rstrip(".")


def _extract_band_scores(text: str) -> dict[str, str]:
    scores: dict[str, str] = {}
    for band in ("listening", "speaking", "reading", "writing"):
        match = re.search(rf"\b{band}\b\D{{0,30}}(\d(?:\.\d)?)", text, re.I)
        if match:
            scores[band] = match.group(1)
    return scores


def _extract_academic_score(text: str) -> str:
    percent_match = re.search(r"(\d{2,3}(?:\.\d+)?)\s*%", text)
    if percent_match:
        return percent_match.group(1)

    score_match = re.search(
        r"\b(?:minimum|score|average|grade|gpa)\D{0,20}(\d{1,3}(?:\.\d+)?)\b",
        text,
        re.IGNORECASE,
    )
    if score_match:
        return score_match.group(1)

    return ""


def _extract_academic_type(text: str) -> str:
    known_types = [
        "Higher Secondary Certificate",
        "All India Senior School Certificate",
        "Indian School Certificate",
        "Senior Secondary Certificate",
        "Intermediate Certificate",
        "Higher Secondary School Certificate",
        "Bachelor's degree",
        "Bachelor degree",
    ]
    lower = text.lower()
    for credential in known_types:
        if credential.lower() in lower:
            return credential
    return ""


def _compact_snippet(text: str, start: int, end: int, padding: int = 120) -> str:
    snippet_start = max(0, start - padding)
    snippet_end = min(len(text), end + padding)
    return " ".join(text[snippet_start:snippet_end].split())
