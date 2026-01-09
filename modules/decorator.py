import pandas as pd

def summarize_answer(question: str, df: pd.DataFrame) -> str:
    # If generator returned an error DataFrame
    if "_error" in df.columns:
        return f"Query execution error: {df['_error'].iloc[0]}"

    # If single scalar result (COUNT(*))
    if df.shape == (1,1):
        val = df.iloc[0,0]
        return f"Answer: {val}"

    # If result is empty
    if len(df) == 0:
        return "No records found for your query."

    # Generic summary for non-trivial tables
    # Show row count and top columns
    cols = list(df.columns)[:4]
    top = df.head(3).to_dict(orient="records")
    return f"Returned {len(df)} rows. Columns: {cols}. Example rows: {top}"
