import pandas as pd

def run_sql(sql: str, conn):
    """
    Executes sql on the provided sqlite3 connection and returns a pandas DataFrame.
    """
    try:
        df = pd.read_sql_query(sql, conn)
        return df
    except Exception as e:
        # Return a DataFrame with error so UI can display
        return pd.DataFrame({"_error": [str(e)]})
