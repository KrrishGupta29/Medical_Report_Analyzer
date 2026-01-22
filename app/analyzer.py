import re
import json
from app.llm_client import call_llm

# ------------------ helpers ------------------

def extract_number(val):
    if val is None:
        return None
    match = re.search(r"[\d.]+", str(val))
    return float(match.group()) if match else None

def parse_range(ref):
    if not ref:
        return None, None
    nums = re.findall(r"[\d.]+", str(ref))
    if len(nums) >= 2:
        return float(nums[0]), float(nums[1])
    return None, None

def is_abnormal(value, ref_range):
    value_num = extract_number(value)
    low, high = parse_range(ref_range)
    if value_num is None or low is None or high is None:
        return False
    return value_num < low or value_num > high

# ------------------ LLM explanation (single call) ------------------

def explain_abnormal_batch(abnormal_tests):
    if not abnormal_tests:
        return {}

    prompt = f"""
Generate ONE short explanation for EACH abnormal test.

STRICT RULES:
- One sentence per test
- No diagnosis
- No treatment advice
- Simple educational language

Return format (JSON preferred but not mandatory):
Test Name: explanation

Abnormal tests:
{json.dumps(abnormal_tests, indent=2)}
"""

    response = call_llm(prompt, max_tokens=400, temperature=0.1)
    print("\n🧠 RAW LLM EXPLANATION OUTPUT:\n", response)

    explanations = {}

    # 🔥 UNIVERSAL ROBUST PARSER (JSON OR TEXT)
    pattern = r'"([^"]+)":\s*"([^"]+)"|([A-Za-z0-9 ()$/]+)\s*:\s*(.+)'

    for match in re.finditer(pattern, response):
        if match.group(1) and match.group(2):
            # JSON style
            key = match.group(1).strip()
            val = match.group(2).strip()
        else:
            # Plain text style
            key = match.group(3).strip()
            val = match.group(4).strip()

        explanations[key] = val

    print("✅ FINAL EXPLANATIONS:", explanations)
    return explanations


# ------------------ main analyzer ------------------

def analyze_tests(tests: list):
    results = []
    abnormal_tests = []

    if not isinstance(tests, list):
        return results

    for test in tests:
        if not isinstance(test, dict):
            continue

        name = test.get("test_name")
        value = test.get("value")
        ref = test.get("reference_range")

        if not name or value is None:
            continue

        # Extract numeric part for comparison
        match = re.search(r"[\d.]+", str(value))
        numeric_value = match.group() if match else value

        abnormal = is_abnormal(numeric_value, ref)

        entry = {
            "test_name": name,
            "value": value,
            "status": "Abnormal" if abnormal else "Normal"
        }

        if abnormal:
            abnormal_tests.append({
                "test_name": name,
                "value": numeric_value,
                "reference_range": ref
            })

        results.append(entry)

    explanations = explain_abnormal_batch(abnormal_tests)

    # Attach explanations
    for r in results:
        if r["status"] == "Abnormal":
            r["explanation"] = explanations.get(
                r["test_name"],
                "This value is outside the normal reference range."
            )

    return results
