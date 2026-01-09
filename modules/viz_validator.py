def infer_dataframe_profile(df):
    return {
        "num_rows": df.shape[0],
        "num_cols": df.shape[1],
        "numeric_cols": df.select_dtypes(include="number").columns.tolist(),
        "categorical_cols": df.select_dtypes(exclude="number").columns.tolist(),
        "datetime_cols": df.select_dtypes(include=["datetime64[ns]"]).columns.tolist()
    }


def validate_visualization(df, selected_plot):
    profile = infer_dataframe_profile(df)

    # KPI
    if selected_plot == "KPI / Metric Card":
        if len(profile["numeric_cols"]) != 1:
            return False, "KPI / Metric Card", "this query represents a single aggregated value"

    # Line Chart
    if selected_plot == "Line Chart":
        if not profile["datetime_cols"]:
            return False, "Bar Chart", "line charts are best for time-based trends"

    # Bar Chart
    if selected_plot == "Bar Chart":
        if len(profile["categorical_cols"]) != 1 or len(profile["numeric_cols"]) != 1:
            return False, "Table", "bar charts compare one category against one metric"

    # Pie Chart
    if selected_plot == "Pie Chart":
        if (
            len(profile["categorical_cols"]) != 1
            or len(profile["numeric_cols"]) != 1
            or profile["num_rows"] > 7
        ):
            return False, "Bar Chart", "pie charts work best for small category proportions"

    # Scatter Plot
    if selected_plot == "Scatter Plot":
        if len(profile["numeric_cols"]) != 2:
            return False, "Bar Chart", "scatter plots require two numeric variables"

    # Bar + Line Combo
    if selected_plot == "Bar + Line (Combo Chart)":
        if len(profile["numeric_cols"]) < 2:
            return False, "Bar Chart", "combo charts require two numeric metrics"

    # Histogram
    if selected_plot == "Histogram":
        if len(profile["numeric_cols"]) != 1:
            return False, "Bar Chart", "histograms show distribution of a single numeric variable"

    return True, None, None
