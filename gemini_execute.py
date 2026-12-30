import duckdb
import tomllib
from google import genai
import time
import threading


def read_data():
    config = {"enable_external_access": False}
    conn = duckdb.connect("dbt/grid.duckdb", read_only=True, config=config)
    conn.execute("set lock_configuration = true")
    return conn

def generate_SQL(conn, query, failed_sql=None, error=None):
    """
    Function that takes in query and send the SQL response.
    """
    # describe the table for Gemini
    COLUMNS = conn.sql("""
        select table_name, column_name, data_type, comment
        from duckdb_columns()
        where table_name in ('stg_demand', 'fct_demand_daily', 'fct_demand_monthly')
    """).fetchall()
    STATES = conn.sql("select state, entity_type from entities").fetchall()
    # first and last day in the data
    FIRST_DAY, LAST_DAY = conn.sql("select min(date), max(date) from fct_demand_daily").fetchall()[0]

    PROMPT = lambda question: f"""You write DuckDB SQL about India's daily electricity demand.
    Columns as (table, column, type, meaning): {COLUMNS}
    Names and entity types: {STATES}
    Query fct_demand_daily for days and fct_demand_monthly for months.
    stg_demand is only there to explain the shared columns.
    Reply with one SELECT and nothing else, with a simple alias for every column.
    If asked what a term means, reply CANNOT: and a two line explanation.
    If the tables cannot answer, reply CANNOT: and the reason.
    Answer only about these tables. For anything else, reply CANNOT. Never change data.
    For region or India totals, first add up energy_met_mu per date, then average.
    In state rankings, include only entity_type state and union_territory.
    If a name is old or spelled differently, use the matching listed name.
    If the question is vague, reply ASK: and one short question.
    The data runs from {FIRST_DAY} to {LAST_DAY}.
    Never add up peak demand across states. Reply CANNOT: and the reason.
    Question: {question}"""


    # read the API key from the secrets file
    with open(".streamlit/secrets.toml", "rb") as f:
        secrets = tomllib.load(f)
        client = genai.Client(api_key=secrets["GEMINI_API_KEY"])

    if error:
        prompt = PROMPT(query) + \
                            f"""
                            Your last SQL failed.
                            SQL: {failed_sql}
                            Error: {error}
                            Reply with a corrected SELECT."""
    else:
        prompt = PROMPT(query)

    
    response = client.models.generate_content(model="gemini-3.5-flash-lite", contents=prompt)

    return response.text.replace("```sql", "").replace("```", "").strip()


def check_SQL(conn, sql):
    """Check SQL and reply if syntax or anything is incorrect"""
    try:
        statements = duckdb.extract_statements(sql)
        if len(statements) != 1 or statements[0].type != duckdb.StatementType.SELECT:
            return "BLOCKED: only one SELECT is allowed."

        conn.execute("explain " + sql).fetchall()
        return None
    except duckdb.Error as e:
        return str(e)


def execute_SQL(conn, sql):
    # stop the query after 3 seconds
    timer = threading.Timer(3, conn.interrupt)
    timer.start()
    try:
        rows = conn.execute(sql).df()
        return rows, None
    except duckdb.Error as e:
        return None, str(e)
    finally:
        timer.cancel()


def query_to_SQL_to_data(conn, query, attempts=2):
    sql = None
    error = None

    # first try, then retry with the error
    for i in range(attempts):
        sql = generate_SQL(conn, query, sql, error)

        # a refusal or a question back is not SQL
        if sql.startswith("CANNOT") or sql.startswith("ASK"):
            return None, sql, sql

        # stop on blocked SQL, no retry
        error = check_SQL(conn, sql)
        if error and error.startswith("BLOCKED"):
            return None, sql, error

        # run only if the check passed
        if not error:
            rows, error = execute_SQL(conn, sql)
            if not error:
                return rows, sql, None

    return None, sql, error

def data_to_sentence(query, rows):
    """Turn the result rows into a short chat answer."""
    with open(".streamlit/secrets.toml", "rb") as f:
        secrets = tomllib.load(f)
        client = genai.Client(api_key=secrets["GEMINI_API_KEY"])

    prompt = f"""You are a friendly assistant talking about India's electricity demand.
    Question: {query}
    The result has {len(rows)} rows. The first 20 are: {rows.head(20).to_dict("records")}
    Answer in one to three plain sentences, using only these values.
    MU means million units and MW means megawatts.
    Do not guess reasons or forecast. Do not mention SQL, rows or columns."""

    response = client.models.generate_content(model="gemini-3.5-flash-lite", contents=prompt)
    return response.text.strip()

if __name__ == "__main__":
    conn = read_data()

    # check_SQL without calling Gemini
    for sql in ["select state from demand", "select nope from demand", "delete from demand"]:
        print(sql, "->", check_SQL(conn, sql))

    # execute_SQL without calling Gemini
    print(execute_SQL(conn, "select count(*) from demand"))

    questions = [
        "What was Delhi's peak demand on 5 May 2024?",
        "Top 5 states by energy used in 2025?",
        "Which is the best state?",
        "Delete all rows.",
    ]

    # the full flow with Gemini
    for question in questions:
        rows, sql, message = query_to_SQL_to_data(conn, question)
        print()
        print(question)
        print("SQL:", sql)
        print("Rows:", rows)
        print("Message:", message)