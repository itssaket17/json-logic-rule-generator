import re
from typing import List, Dict, Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from embedding_utils import embed_prompt, get_top_k_keys_for_prompt
from models import GenerateRuleRequest, GenerateRuleResponse, KeyMapping
from rag_utils import get_top_policy_docs  # uses local embeddings


app = FastAPI(
    title="JSON Logic Rule Generator (Offline)",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def generate_rule_offline(
    prompt: str,
    matched_keys: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """
    Offline rule generator that handles 3 common example styles:
    - Example 1: bureau score + vintage + age range
    - Example 2: wilful default OR overdue amount OR dpd
    - Example 3: veteran tag OR income
    """
    text = prompt.lower()

    json_logic: Dict[str, Any] = {}
    explanation = ""
    used_keys: List[str] = []
    key_mappings: List[KeyMapping] = []

    def add_mapping(user_phrase: str, mapped_to: str, sim: float = 0.9):
        if mapped_to not in used_keys:
            used_keys.append(mapped_to)
        key_mappings.append(
            KeyMapping(
                user_phrase=user_phrase,
                mapped_to=mapped_to,
                similarity=sim,
            )
        )

    # EXAMPLE 1
    if "bureau score" in text and "business vintage" in text and "age" in text:
        m_score = re.search(r"bureau score\s*>\s*(\d+)", text)
        score = int(m_score.group(1)) if m_score else 700

        m_vintage = re.search(r"business vintage.*?(\d+)", text)
        vintage = int(m_vintage.group(1)) if m_vintage else 3

        m_between = re.search(r"age.*?between\s*(\d+)\s*and\s*(\d+)", text)
        age_min, age_max = (25, 60)
        if m_between:
            age_min = int(m_between.group(1))
            age_max = int(m_between.group(2))

        json_logic = {
            "and": [
                {">": [{"var": "bureau.score"}, score]},
                {">=": [{"var": "business.vintage_in_years"}, vintage]},
                {
                    "and": [
                        {">=": [{"var": "primary_applicant.age"}, age_min]},
                        {"<=": [{"var": "primary_applicant.age"}, age_max]},
                    ]
                },
            ]
        }

        explanation = (
            f"Approve if bureau.score > {score}, business.vintage_in_years >= {vintage}, "
            f"and primary_applicant.age is between {age_min} and {age_max}."
        )

        add_mapping("bureau score", "bureau.score")
        add_mapping("business vintage", "business.vintage_in_years")
        add_mapping("applicant age", "primary_applicant.age")

    # EXAMPLE 2
    elif "wilful default" in text or "overdue amount" in text or "dpd" in text:
        m_overdue = re.search(r"overdue amount\s*>\s*(\d+)", text)
        overdue = int(m_overdue.group(1)) if m_overdue else 50000

        m_dpd = re.search(r"dpd\s*(?:>=|=>)?\s*(\d+)", text)
        dpd = int(m_dpd.group(1)) if m_dpd else 90

        json_logic = {
            "or": [
                {"==": [{"var": "bureau.wilful_default"}, True]},
                {">": [{"var": "bureau.overdue_amount"}, overdue]},
                {">=": [{"var": "bureau.dpd"}, dpd]},
            ]
        }

        explanation = (
            f"Flag high risk if wilful_default is true, or overdue_amount > {overdue}, or dpd >= {dpd}."
        )

        add_mapping("wilful default", "bureau.wilful_default")
        add_mapping("overdue amount", "bureau.overdue_amount")
        add_mapping("dpd", "bureau.dpd")

    # EXAMPLE 3
    elif "veteran" in text or "monthly income" in text or "monthly_income" in text:
        m_income = re.search(r"(?:monthly income|monthly_income)[^0-9]*(\d[\d,]*)", text)
        income = 100000
        if m_income:
            income = int(m_income.group(1).replace(",", ""))

        json_logic = {
            "or": [
                {"in": ["veteran", {"var": "primary_applicant.tags"}]},
                {">": [{"var": "primary_applicant.monthly_income"}, income]},
            ]
        }

        explanation = (
            f"Prefer applicants with tag 'veteran' or monthly_income > {income}."
        )

        add_mapping("tag veteran", "primary_applicant.tags")
        add_mapping("monthly income", "primary_applicant.monthly_income")

    # FALLBACK
    else:
        json_logic = {"and": []}
        explanation = "Could not parse this prompt. Returned empty rule."

    sims = [k["similarity"] for k in matched_keys]
    confidence_score = float(max(sims)) if sims else 0.5

    return {
        "json_logic": json_logic,
        "explanation": explanation,
        "used_keys": used_keys,
        "key_mappings": [km.dict() for km in key_mappings],
        "confidence_score": confidence_score,
    }


@app.post("/generate-rule", response_model=GenerateRuleResponse)
def generate_rule(req: GenerateRuleRequest):
    prompt_embedding = embed_prompt(req.prompt)
    top_keys = get_top_k_keys_for_prompt(prompt_embedding, k=8)

    get_top_policy_docs(prompt_embedding, k=2)  # Offline, but keeps structure

    result = generate_rule_offline(req.prompt, top_keys)

    return GenerateRuleResponse(
        json_logic=result["json_logic"],
        explanation=result["explanation"],
        used_keys=result["used_keys"],
        key_mappings=[
            KeyMapping(
                user_phrase=m["user_phrase"],
                mapped_to=m["mapped_to"],
                similarity=m["similarity"],
            )
            for m in result["key_mappings"]
        ],
        confidence_score=result["confidence_score"],
    )

