import os
import json
from groq import Groq
from config.prompts import SQL_GENERATION_PROMPT
from pathlib import Path

client = Groq(api_key=os.getenv("GROQ_API_KEY"))
MODEL_NAME = "llama-3.3-70b-versatile"

# Load metadata once
METADATA_PATH = Path("schema/metadata.json")
with open(METADATA_PATH, "r") as f:
    METADATA = json.load(f)


def generate_sql(question: str, schema: str) -> str:
    """
    Generate SQL from natural language question using LLM.
    Handles both aggregated and distribution-style questions correctly.
    """

    # ============================
    #  CRITICAL SEMANTIC RULES
    # ============================
    semantic_rules = """
IMPORTANT SEMANTIC RULES (MUST FOLLOW):

1. DISTRIBUTION / VARIATION QUESTIONS
If the question asks about:
- variation
- distribution
- spread
- range
- outliers
- quartiles
- how a numeric field varies by a category

THEN:
- DO NOT use COUNT, SUM, AVG, MIN, MAX
- DO NOT use GROUP BY
- ALWAYS return RAW numeric values

Example:
Question: "How does patient age vary by TherapyArea?"
Correct SQL:
SELECT TherapyArea, Age
FROM Patients
WHERE Age IS NOT NULL

2. AGGREGATION QUESTIONS
Only use COUNT / SUM / AVG when the question explicitly asks:
- how many
- total
- count
- average
- share
- percentage

Example:
Question: "How many patients per TherapyArea?"
Correct SQL:
SELECT TherapyArea, COUNT(*) AS Value
FROM Patients
GROUP BY TherapyArea

3. NEVER guess aggregation.
Aggregation must be explicitly requested.
"""

    # ============================
    # Build final prompt
    # ============================
    prompt = SQL_GENERATION_PROMPT.format(
        schema=schema,
        question=question
    )

    prompt += "\n\n" + semantic_rules

    # 🔹 Inject metadata for grounding
    prompt += "\n\nDATASET METADATA:\n"
    prompt += json.dumps(METADATA, indent=2)

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.0,
        max_tokens=512
    )

    sql = response.choices[0].message.content.strip()
    sql = sql.replace("```sql", "").replace("```", "").strip()

    return sql
