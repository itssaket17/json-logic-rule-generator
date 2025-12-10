POLICY_DOCS = [
    {
        "id": "policy_1",
        "title": "Minimum bureau score requirement",
        "text": (
            "For all standard products, the minimum bureau.score should be 600. "
            "Applicants with score below 600 are considered high risk."
        ),
    },
    {
        "id": "policy_2",
        "title": "Preferred business vintage and age",
        "text": (
            "Preferred customers typically have business.vintage_in_years of at least 3 years "
            "and primary_applicant.age between 25 and 60 years."
        ),
    },
    {
        "id": "policy_3",
        "title": "High risk conditions based on bureau",
        "text": (
            "Any applicant with bureau.wilful_default true, suit filed, or overdue_amount "
            "greater than 50000 should be flagged as high risk."
        ),
    },
]
