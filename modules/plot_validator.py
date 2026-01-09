from groq import Groq
import pandas as pd

client = Groq()

def llm_explain_plot_issue(
    question: str,
    plot_type: str,
    df: pd.DataFrame,
    engine_reason: str
):
    """
    Uses LLM to explain why a visualization is not suitable
    and suggests a better visualization.
    Falls back gracefully if LLM fails.
    """

    prompt = f"""
You are an expert data analyst.

User question:
"{question}"

User selected visualization:
"{plot_type}"

Result dataset columns:
{list(df.columns)}

Technical reason the plot could not be rendered:
"{engine_reason}"

TASK:
1. Explain clearly (2–3 sentences) why this visualization is NOT suitable.
2. Suggest ONE best alternative visualization from this list:
   - KPI / Metric Card
   - Table
   - Line Chart
   - Bar Chart
   - Pie Chart
   - Scatter Plot
   - Bar + Line (Combo Chart)
   - Histogram

Respond STRICTLY in this format:
Explanation: <text>
Suggested Plot: <plot name>
"""

    try:
        response = client.chat.completions.create(
            model="llama-3.1-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3
        )

        content = response.choices[0].message.content.strip()

        explanation = None
        suggested_plot = None

        for line in content.splitlines():
            if line.lower().startswith("explanation:"):
                explanation = line.split(":", 1)[1].strip()
            elif line.lower().startswith("suggested plot:"):
                suggested_plot = line.split(":", 1)[1].strip()

        if explanation and suggested_plot:
            return explanation, suggested_plot

        # If LLM response format is wrong → fallback
        raise ValueError("LLM response format invalid")

    except Exception:
        # 🔁 GRACEFUL FALLBACK (NO CRASH)
        fallback_explanation = (
            f"The selected visualization is not suitable for this result. "
            f"{engine_reason}"
        )

        fallback_plot = "Bar Chart" if df.select_dtypes(include="number").shape[1] >= 1 else "Table"

        return fallback_explanation, fallback_plot
