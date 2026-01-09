from groq import Groq
import os

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def normalize_question(question: str) -> str:
    prompt = f"""
Fix spelling, grammar, and rewrite this as a clear analytics question.
Do NOT change the meaning.

User input:
"{question}"

Return ONLY the corrected question.
"""
    resp = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    )

    return resp.choices[0].message.content.strip()
