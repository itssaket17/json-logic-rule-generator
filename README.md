# JSON Logic Rule Generator (AI-Powered with Embeddings + Lightweight RAG)

An AI-powered backend service that converts natural-language rules*into valid JSON Logic using:

- Embeddings for semantic key-matching  
- Optional lightweight RAG for policy-aware rule generation  
- Strict use of only allowed fields (`SAMPLE_STORE_KEYS`)  
- Fully explainable output (key mappings, confidence score, explanation)

This project was built as part of the AI Developer Assignment for Crego.ai.

---

# Features

#1. Natural Language → JSON Logic Conversion
Converts English instructions into JSON Logic rules, ensuring syntactic validity and key restrictions.

# 2. Embedding-Based Key Mapping
Uses `sentence-transformers` embeddings to semantically map user phrases to technical keys.

Example:  
- “bureau score” → `bureau.score`  
- “business age” → `business.vintage_in_years`

#3. Lightweight RAG (Optional)
A small retrieval layer that fetches relevant policy snippets to guide rule creation.

#4. Explainability Outputs
Every response includes:
- `json_logic`
- `explanation`
- `used_keys`
- `key_mappings` with similarity
- `confidence_score` (0–1)

---

#Project Structure

```
json-logic-rule-generator/
│
├── app.py                        # FastAPI app and /generate-rule endpoint
├── models.py                     # Pydantic models
├── sample_store_keys.py          # Whitelisted keys
├── embedding_utils.py            # Embeddings + cosine similarity logic
├── rag_utils.py                  # Lightweight RAG implementation
├── policy_docs.py                # Local policy snippets
├── tests_examples.py             # Hard-coded test runner
│
├── requirements.txt
├── .gitignore
└── README.md
```

---

# Tech Stack

- **Python 3.11+**
- **FastAPI**
- **Uvicorn**
- **Sentence-Transformers**
- **NumPy**
- **Pydantic**

---

#  Installation & Setup

#1. Clone the repository

```bash
git clone https://github.com/itssaket17/json-logic-rule-generator.git
cd json-logic-rule-generator
```

#2. Create virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

# 3. Install requirements

```bash
pip install -r requirements.txt
```

# 4. Run server

```bash
uvicorn app:app --reload
```

---

# API Usage

### **POST /generate-rule**

Request:

```json
{
  "prompt": "Approve if bureau score > 700 and business vintage >= 3 years.",
  "context_docs": []
}
```

Response:

```json
{
  "json_logic": {
    "and": [
      { ">": [ { "var": "bureau.score" }, 700 ] },
      { ">=": [ { "var": "business.vintage_in_years" }, 3 ] }
    ]
  },
  "explanation": "Approve if bureau.score > 700 and business vintage ≥ 3 years.",
  "used_keys": ["bureau.score", "business.vintage_in_years"],
  "key_mappings": [
    { "user_phrase": "bureau score", "mapped_to": "bureau.score", "similarity": 0.90 }
  ],
  "confidence_score": 0.47
}
```

---

# Hard-Coded Test Examples

Run:

```bash
python tests_examples.py
```

Outputs:
- Prompt  
- JSON Logic  
- Explanation  
- Key mappings  
- Confidence score  

---

#Author

Saket
GitHub: https://github.com/itssaket17
