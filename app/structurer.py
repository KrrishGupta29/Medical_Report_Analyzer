import re

junk_keywords = ["lab", "sex", "pid", "instruments", "collected on", "age"]

def is_candidate_line(line):
    line = line.lower()
    if any(word in line for word in junk_keywords):
        return False
    return any(c.isdigit() for c in line) and len(line) > 5


def parse_test_line(line):
    """
    Handles:
    - Missing reference range
    - Joined units
    - OCR spacing issues
    """

    # Normalize spaces
    line = re.sub(r"\s+", " ", line.strip())

    # Extract value (first number + optional unit)
    value_match = re.search(r"(\d+(\.\d+)?\s*[a-zA-Z/%]*)", line)
    if not value_match:
        return None

    value = value_match.group(1)

    # Split name from value
    name_part = line[:value_match.start()].strip()
    if len(name_part) < 3:
        return None

    # Extract reference range (optional)
    range_match = re.search(r"(\d+(\.\d+)?\s*[-–]\s*\d+(\.\d+)?\s*[a-zA-Z/%]*)", line)
    reference_range = range_match.group(1) if range_match else None

    return {
        "test_name": name_part,
        "value": value,
        "reference_range": reference_range
    }

def structure_report(raw_text):
    tests = []

    for line in raw_text.splitlines():
        if not is_candidate_line(line):
            continue

        parsed = parse_test_line(line)
        if parsed:
            tests.append(parsed)

    return tests
