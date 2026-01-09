import os
import sqlite3
import pandas as pd
import streamlit as st

from modules.sql_generator import generate_sql
from modules.validator import validate_sql
from modules.executor import run_sql
from modules.plot_engine import render_plot
from modules.plot_validator import llm_explain_plot_issue  # 🔥 LLM ONLY

# =========================================================
# BOOKMARK HELPERS
# =========================================================
def init_bookmark_table(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS bookmarked_queries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            query_name TEXT,
            user_question TEXT,
            generated_sql TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()

def save_bookmark(conn, name, question, sql):
    conn.execute(
        "INSERT INTO bookmarked_queries (query_name, user_question, generated_sql) VALUES (?, ?, ?)",
        (name, question, sql)
    )
    conn.commit()

def get_bookmarks(conn):
    return conn.execute(
        "SELECT id, query_name, user_question, generated_sql FROM bookmarked_queries ORDER BY created_at DESC"
    ).fetchall()

# =========================================================
# PAGE CONFIG
# =========================================================
st.set_page_config(page_title="Pharma Analytics AI", page_icon="💊", layout="wide")
st.title(" Pharma Analytics AI")
st.caption("Ask questions in plain English. Get SQL, tables, charts, and insights.")

# =========================================================
# SESSION STATE INIT
# =========================================================
if "question" not in st.session_state:
    st.session_state.question = ""

if "result_df" not in st.session_state:
    st.session_state.result_df = None

if "safe_sql" not in st.session_state:
    st.session_state.safe_sql = None

# =========================================================
# DATA LOADING
# =========================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, "data", "Patient_Data.csv")
DB_PATH = os.path.join(BASE_DIR, "db", "pharma.db")

uploaded_file = st.file_uploader("Upload Patient CSV", type=["csv"])
df = pd.read_csv(uploaded_file) if uploaded_file else pd.read_csv(CSV_PATH)
df.columns = df.columns.str.strip().str.replace(" ", "", regex=False)

conn = sqlite3.connect(DB_PATH, check_same_thread=False)
init_bookmark_table(conn)

conn.execute("DROP TABLE IF EXISTS Patients")
df.to_sql("Patients", conn, if_exists="replace", index=False)

schema = "TABLE Patients (" + ", ".join(df.columns) + ")"

# =========================================================
# SIDEBAR: SAVED QUERIES
# =========================================================
st.sidebar.header(" Saved Queries")

for b_id, b_name, b_question, b_sql in get_bookmarks(conn):
    if st.sidebar.button(f"▶ {b_name}", key=f"bm_{b_id}"):
        st.session_state.question = b_question
        st.session_state.safe_sql = b_sql
        st.session_state.result_df = run_sql(b_sql, conn)

# =========================================================
# QUESTION INPUT
# =========================================================
question = st.text_input(
    "Ask your question",
    value=st.session_state.question,
    placeholder="e.g. How many patients by TherapyArea?"
)

run_clicked = st.button("Run", type="primary")

# =========================================================
# RUN QUERY (ONLY COMPUTE)
# =========================================================
if run_clicked and question.strip():
    raw_sql = generate_sql(question, schema)
    safe_sql = validate_sql(raw_sql)

    st.session_state.question = question
    st.session_state.safe_sql = safe_sql
    st.session_state.result_df = run_sql(safe_sql, conn)

# =========================================================
# DISPLAY RESULTS
# =========================================================
if st.session_state.result_df is not None:

    result_df = st.session_state.result_df

    with st.expander(" Generated SQL"):
        st.code(st.session_state.safe_sql, language="sql")

    # ================= BOOKMARK =================
    with st.expander(" Bookmark this query"):
        bookmark_name = st.text_input("Bookmark name")
        if st.button("Save Query"):
            if bookmark_name:
                save_bookmark(
                    conn,
                    bookmark_name,
                    st.session_state.question,
                    st.session_state.safe_sql
                )
                st.success("Query saved successfully")
            else:
                st.warning("Please enter a bookmark name")

    st.subheader(" Result")
    st.dataframe(result_df, use_container_width=True)

    # =====================================================
    # VISUALIZATION (LLM-INTELLIGENT)
    # =====================================================
    with st.form("viz_form"):
        viz_option = st.selectbox(
            "Choose Visualization",
            [
                "KPI / Metric Card",
                "Table",
                "Line Chart",
                "Bar Chart",
                "Pie Chart",
                "Scatter Plot",
                "Bar + Line (Combo Chart)",
                "Histogram"
            ],
            index=1
        )
        apply_viz = st.form_submit_button("Apply Visualization")

    if apply_viz:

        # 🔧 Try rendering directly
        fig, engine_reason = render_plot(
            result_df,
            title="Visualization",
            question=st.session_state.question,
            plot_type=viz_option
        )

        if fig:
            st.subheader(" Visualization")
            st.plotly_chart(fig, use_container_width=True)

        else:
            # 🧠 LLM explains + suggests
            explanation, suggested_plot = llm_explain_plot_issue(
                st.session_state.question,
                viz_option,
                result_df,
                engine_reason
            )

            st.warning(f" {explanation}")
            st.info(f" Suggested visualization: **{suggested_plot}**")

            # 🔁 Auto-render suggested plot
            fig2, _ = render_plot(
                result_df,
                title="Suggested Visualization",
                question=st.session_state.question,
                plot_type=suggested_plot
            )

            if fig2:
                st.subheader(" Suggested Visualization")
                st.plotly_chart(fig2, use_container_width=True)

    # =====================================================
    # DOWNLOAD
    # =====================================================
    st.download_button(
        " Download CSV",
        result_df.to_csv(index=False),
        file_name="result.csv"
    )
