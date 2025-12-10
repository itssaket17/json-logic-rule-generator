import json
import requests

BASE_URL = "http://localhost:8000"

TEST_PROMPTS = [
    "Approve if bureau score > 700 and business vintage at least 3 years and applicant age between 25 and 60.",
    "Flag as high risk if wilful default is true OR overdue amount > 50000 OR bureau.dpd >= 90.",
    "Prefer applicants with tag 'veteran' OR with monthly_income > 1,00,000.",
]

def run_tests():
    for prompt in TEST_PROMPTS:
        print("=" * 80)
        print("PROMPT:")
        print(prompt)
        print("-" * 80)

        payload = {
            "prompt": prompt,
            "context_docs": [],
        }

        resp = requests.post(f"{BASE_URL}/generate-rule", json=payload)
        if resp.status_code != 200:
            print("Error:", resp.status_code, resp.text)
            continue

        data = resp.json()
        print("JSON LOGIC:")
        print(json.dumps(data["json_logic"], indent=2))
        print("\nEXPLANATION:")
        print(data["explanation"])
        print("\nUSED KEYS:")
        print(data["used_keys"])
        print("\nKEY MAPPINGS:")
        print(json.dumps(data["key_mappings"], indent=2))
        print("\nCONFIDENCE SCORE:", data["confidence_score"])
        print("=" * 80)
        print()

if __name__ == "__main__":
    run_tests()
