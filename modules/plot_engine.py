import plotly.express as px
import pandas as pd


def render_plot(df: pd.DataFrame, title: str, question: str, plot_type: str):
    """
    Try to render a plot.
    Returns:
        fig (plotly Figure or None),
        reason (str or None)
    """

    # ================= BASIC SAFETY =================
    if df is None or df.empty:
        return None, "No data available to visualize."

    numeric_cols = df.select_dtypes(include="number").columns.tolist()
    cat_cols = df.select_dtypes(exclude="number").columns.tolist()
    datetime_cols = df.select_dtypes(include=["datetime64[ns]"]).columns.tolist()

    # ================= KPI / TABLE =================
    if plot_type in ("KPI / Metric Card", "Table"):
        return None, "This visualization does not require a chart."

    # ================= LINE CHART =================
    if plot_type == "Line Chart":
        if not datetime_cols:
            return None, "Line charts require a date/time column."
        if not numeric_cols:
            return None, "Line charts require numeric values."

        return (
            px.line(df, x=datetime_cols[0], y=numeric_cols[0], title=title),
            None
        )

    # ================= BAR CHART =================
    if plot_type == "Bar Chart":
        if not cat_cols or not numeric_cols:
            return None, "Bar charts require categorical and numeric columns."

        return (
            px.bar(df, x=cat_cols[0], y=numeric_cols[0], title=title),
            None
        )

    # ================= PIE CHART =================
    if plot_type == "Pie Chart":
        if not cat_cols or not numeric_cols:
            return None, "Pie charts require category and numeric columns."

        return (
            px.pie(df, names=cat_cols[0], values=numeric_cols[0], title=title),
            None
        )

    # ================= SCATTER =================
    if plot_type == "Scatter Plot":
        if len(numeric_cols) < 2:
            return None, "Scatter plots require two numeric columns."

        return (
            px.scatter(df, x=numeric_cols[0], y=numeric_cols[1], title=title),
            None
        )

    # ================= HISTOGRAM =================
    if plot_type == "Histogram":
        if not numeric_cols:
            return None, "Histogram requires numeric data."

        return (
            px.histogram(df, x=numeric_cols[0], title=title),
            None
        )

    # ================= COMBO =================
    if plot_type == "Bar + Line (Combo Chart)":
        if len(numeric_cols) < 2:
            return None, "Combo chart requires two numeric columns."

        x = cat_cols[0] if cat_cols else datetime_cols[0]

        fig = px.bar(df, x=x, y=numeric_cols[0], title=title)
        fig.add_scatter(
            x=df[x],
            y=df[numeric_cols[1]],
            mode="lines+markers",
            name=numeric_cols[1]
        )

        return fig, None

    # ================= FALLBACK =================
    return None, "Unsupported visualization type."
