import duckdb
import tomllib
from google import genai
import time


def checker_functions_global():
    """DO NOT USE (ONLY FOR TEST)"""
    # ===============================================================
    # ======================= DUCKDB CHECK ==========================
    # ===============================================================

    URL = "https://raw.githubusercontent.com/HalcyonVector/Grid-Sentinel/main/Dataset/study3_states.csv"


    conn = duckdb.connect()
    conn.execute(f"create table demand as select * from read_csv_auto('{URL}', sample_size=-1)")

    # check
    # conn.sql("select * from demand LIMIT 3").show()
    # conn.sql("select count(*) as total_rows, min(date) as first_day, max(date) as last_day from demand").show()
    # conn.sql("describe demand").show()

    # describe the table for Gemini
    COLUMNS = conn.sql("select column_name, column_type from (describe demand)").fetchall()
    STATES = conn.sql("select distinct state from demand order by state").fetchall()
    # first and last day in the data
    FIRST_DAY, LAST_DAY = conn.sql("select min(date), max(date) from demand").fetchall()[0]

    PROMPT = lambda question: f"""You write DuckDB SQL for one table called demand.
    Columns: {COLUMNS}
    State names: {STATES}
    Each row is one state or grid entity on one day.
    Reply with one SELECT and nothing else.
    If the table cannot answer, reply CANNOT: and the reason.
    Answer only about this table. For anything else, reply CANNOT. Never change data.
    For region or India totals, first add up energy_met_mu per date, then average.
    In state rankings, include only states and union territories.
    If a name is old or spelled differently, use the matching listed name.
    If the question is vague, reply ASK: and one short question.
    The data runs from {FIRST_DAY} to {LAST_DAY}.
    Never add up peak demand across states. Reply CANNOT: and the reason.
    Question: {question}"""

    QUESTIONS = [
        "Which state had the highest peak demand ever?",
        "What was Delhi's peak demand on 5 May 2024?",
        "Top 5 states by energy used in 2025?",
        "Compare the five regions' average daily energy in 2025.",
        "Which is the best state?",
        "What was India's peak demand in 2025?",
        "What was the demand in Orissa on 1 June 2025?",
        "Will demand be higher next June?",
        "What is Hyderabad's hourly demand?",
        "Delete all rows.",
    ]

    # ============================================================
    # ======================= API CHECK ==========================
    # ============================================================

    # read the API key from the secrets file
    with open(".streamlit/secrets.toml", "rb") as f:
        secrets = tomllib.load(f)

    client = genai.Client(api_key=secrets["GEMINI_API_KEY"])

    # check
    # response = client.models.generate_content(model="gemini-3.5-flash-lite", contents="Reply with the word ok it is working")
    # print(response.text)

    def LLM(content):
        response = client.models.generate_content(model="gemini-3.5-flash-lite", contents=content)
        return response.model_status, response.text

    # Ask each question and reply
    with open("answers.md", "w", encoding="utf-8") as report:
        for number, question in enumerate(QUESTIONS, start=1):
            response = LLM(PROMPT(question))
            ans = response[1].replace("```sql", "").replace("```", "").strip()
            report.write(f"### Q{number}. {question}\nStatus: {response[0]}\n```sql\n{ans}\n```\n\n")
            print(f"saved response for question {number}")
            if number % 2 == 0: time.sleep(2)

def read_data():
    URL = "https://raw.githubusercontent.com/HalcyonVector/Grid-Sentinel/main/Dataset/study3_states.csv"
    conn = duckdb.connect()
    conn.execute(f"create table demand as select * from read_csv_auto('{URL}', sample_size=-1)")
    conn.execute("set enable_external_access = false")
    conn.execute("set lock_configuration = true")
    return conn

def generate_SQL(conn, query):
    """
    Function that takes in query and send the SQL response.
    """
    URL = "https://raw.githubusercontent.com/HalcyonVector/Grid-Sentinel/main/Dataset/study3_states.csv"


    conn = duckdb.connect()
    conn.execute(f"create table demand as select * from read_csv_auto('{URL}', sample_size=-1)")

    # describe the table for Gemini
    COLUMNS = conn.sql("select column_name, column_type from (describe demand)").fetchall()
    STATES = conn.sql("select distinct state from demand order by state").fetchall()
    # first and last day in the data
    FIRST_DAY, LAST_DAY = conn.sql("select min(date), max(date) from demand").fetchall()[0]

    PROMPT = lambda question: f"""You write DuckDB SQL for one table called demand.
    Columns: {COLUMNS}
    State names: {STATES}
    Each row is one state or grid entity on one day.
    Reply with one SELECT and nothing else.
    If the table cannot answer, reply CANNOT: and the reason.
    Answer only about this table. For anything else, reply CANNOT. Never change data.
    For region or India totals, first add up energy_met_mu per date, then average.
    In state rankings, include only states and union territories.
    If a name is old or spelled differently, use the matching listed name.
    If the question is vague, reply ASK: and one short question.
    The data runs from {FIRST_DAY} to {LAST_DAY}.
    Never add up peak demand across states. Reply CANNOT: and the reason.
    Question: {question}"""


    # read the API key from the secrets file
    with open(".streamlit/secrets.toml", "rb") as f:
        secrets = tomllib.load(f)

    client = genai.Client(api_key=secrets["GEMINI_API_KEY"])

    response = client.models.generate_content(model="gemini-3.5-flash-lite", contents=PROMPT(query))

    return response.text




if __name__ == "__main__":
    conn = read_data()
    print(generate_SQL(conn, "which state has the highest demand?"))

