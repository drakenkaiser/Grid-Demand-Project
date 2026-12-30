import duckdb
import streamlit as st

from queries import QUERIES


# open the database once, read only
@st.cache_resource
def get_connection():
    conn = duckdb.connect("dbt/grid.duckdb", read_only=True, config={"enable_external_access": False})
    conn.execute("set lock_configuration = true")
    return conn


st.title("India's electricity demand")

question = st.pills("Suggested questions", list(QUERIES))

# run the saved SQL and draw it
if question:
    sql = QUERIES[question]
    df = get_connection().cursor().execute(sql).df()
    x, y = df.columns

    if x == "month":
        st.line_chart(df, x=x, y=y)
    else:
        st.bar_chart(df, x=x, y=y, sort=False)

    month_format = {"month": st.column_config.DateColumn(format="MMM YYYY")}
    st.dataframe(df, hide_index=True, column_config=month_format)
    st.code(sql, language="sql")

st.caption("Data: Grid-Sentinel by Halcyon Vector, from NLDC / Grid-India reports. CC BY-SA 4.0.")