from openai import OpenAI

# Initialize client (reuse your existing setup if any)
client = OpenAI(api_key="YOUR_API_KEY_HERE")


def classify_intent(question: str) -> str:
    """
    Uses LLM ONLY to classify user intent.
    Returns: 'visual' or 'table'
    """

    system_prompt = """
    You are an intent classifier.

    Task:
    Classify whether the user wants:
    - visual → chart, trend, comparison, distribution, visualization
    - table → numbers, list, count, raw data

    Rules:
    - Answer with ONLY ONE WORD
    - Output must be either: visual OR table
    - No explanation
    """

    response = client.chat.completions.create(
        model="gpt-4o-mini",   # or any lightweight model
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": question}
        ],
        temperature=0
    )

    intent = response.choices[0].message.content.strip().lower()

    # Safety fallback
    if intent not in {"visual", "table"}:
        return "table"

    return intent
