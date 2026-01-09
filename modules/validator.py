import re

# Date columns EXACTLY as they exist in the DB/schema
DATE_COLUMNS = ["REGISTRATIONDATE", "INFUSIONDATE"]

# Common LLM mistakes → correct column names
COLUMN_ALIASES = {
    "INFUSION_DATE": "InfusionDate",      # underscore → correct
    "REGISTRATIONDATE": "RegistrationDate"
}

def validate_sql(sql: str) -> str:
    if not sql or not isinstance(sql, str):
        raise ValueError("No SQL returned by generator.")

    # Normalize for checks
    upper = sql.upper()

    # --------------------------------------------------
    # 1. Block destructive statements
    # --------------------------------------------------
    forbidden = ["DROP ", "DELETE ", "UPDATE ", "ALTER ", "INSERT "]
    for token in forbidden:
        if token in upper:
            raise ValueError(f"Unsafe SQL detected: contains '{token.strip()}'")

    # --------------------------------------------------
    # 2. Auto-fix common column alias mistakes
    # --------------------------------------------------
    for wrong, correct in COLUMN_ALIASES.items():
        if wrong in upper:
            sql = re.sub(rf"\b{wrong}\b", correct, sql, flags=re.I)

    # Recompute uppercase after auto-fix
    upper = sql.upper()

    # --------------------------------------------------
    # 3. Block LIKE on date columns
    # --------------------------------------------------
    if "LIKE" in upper:
        for col in DATE_COLUMNS:
            if col in upper:
                raise ValueError(
                    f"Invalid SQL: LIKE is not allowed on date column {col}. "
                    "Use strftime('%Y', column) instead."
                )

    # --------------------------------------------------
    # 4. Cleanup & allow read-only queries only
    # --------------------------------------------------
    sql = sql.strip().rstrip(";")

    if not re.match(r"^\s*(SELECT|WITH|PRAGMA)", sql, re.I):
        raise ValueError("Only SELECT / WITH / PRAGMA queries are allowed in this POC.")

    return sql
