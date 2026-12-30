import altair as alt
import streamlit as st
from pandas.api.types import is_datetime64_any_dtype, is_numeric_dtype

from gemini_execute import data_to_sentence, query_to_SQL_to_data, read_data
from queries import QUERIES

LIMIT = 10
COLOR = "#123456"

st.set_page_config(page_title="India's electricity demand", page_icon="⚡", layout="wide")

# banner and cards
st.html(f"""<style>
.block-container {{padding: 3.8rem 2rem 0.5rem;}}
.banner {{background: {COLOR}; color: #ffffff; border-radius: 10px; padding: 10px 20px;
    display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px;}}
.banner h1 {{color: #ffffff; font-size: 1.35rem; margin: 0; padding: 0;}}
.banner span {{display: block; font-size: 0.75rem; opacity: 0.75;}}
.banner b {{font-size: 1.1rem;}}
h5 {{color: {COLOR}; padding: 0;}}
</style>""")

# open the database once
@st.cache_resource
def get_connection():
    return read_data()

def query(sql):
    return get_connection().cursor().execute(sql).df()

# split columns into labels and numbers
def chart_columns(df):
    labels = [c for c in df.columns if not is_numeric_dtype(df[c]) or c.lower() in ("year", "yr", "month", "rank")]
    return labels, [c for c in df.columns if c not in labels]

def can_chart(df):
    labels, values = chart_columns(df)
    return len(df) > 1 and len(labels) > 0 and len(values) > 0

def show_chart(df, key):
    labels, values = chart_columns(df)
    x = labels[0]
    group = labels[1] if len(labels) > 1 else None
    is_time = is_datetime64_any_dtype(df[x]) or x.lower() in ("year", "yr", "month")

    # show years as 2025, not 2,025
    if x.lower() in ("year", "yr"):
        df = df.assign(**{x: df[x].astype(str)})

    # pie only for a few positive parts
    kinds = ["Bar", "Line"]
    if group is None and len(df) <= 8 and (df[values[0]] >= 0).all():
        kinds.append("Pie")

    left, right = st.columns(2)
    kind = left.segmented_control("Chart type", kinds, default="Line" if is_time else "Bar", key=f"kind{key}", label_visibility="collapsed")
    y = right.selectbox("Value", values, key=f"value{key}", label_visibility="collapsed") if len(values) > 1 else values[0]

    if kind == "Pie":
        shades = ["#123456", "#0969da", "#54aeff", "#b6e3ff", "#2da44e", "#bf8700", "#8250df", "#6e7781"]
        pie = alt.Chart(df).mark_arc(innerRadius=50).encode(theta=f"{y}:Q", color=alt.Color(f"{x}:N", scale=alt.Scale(range=shades)), tooltip=[x, y])
        st.altair_chart(pie, height=230)
    elif kind == "Line":
        st.line_chart(df, x=x, y=y, color=group or COLOR, x_label="", y_label=y, height=230)
    else:
        st.bar_chart(df, x=x, y=y, color=group or COLOR, sort=False, stack=False, x_label="", y_label=y, height=230)

def show_table(df):
    dates = {name: st.column_config.DateColumn(format="D MMM YYYY") for name in df.columns if is_datetime64_any_dtype(df[name])}
    st.dataframe(df, hide_index=True, column_config=dates, width="stretch")

# keep every question and answer for this visit
def add_to_history(question, rows, sql, message, view):
    st.session_state["count"] += 1
    st.session_state["history"].append({"id": st.session_state["count"], "question": question,
        "rows": rows, "sql": sql, "message": message, "view": view, "sentence": None, "next": []})

def add_saved(question):
    add_to_history(question, query(QUERIES[question]), QUERIES[question], None, "Chart")

def add_saved_question():
    if st.session_state["pick"]:
        add_saved(st.session_state["pick"])
    st.session_state["pick"] = None

# keep the answer and the suggested questions apart
def set_sentence(item, reply):
    lines = reply.split("\n")
    item["sentence"] = "\n".join(line for line in lines if not line.startswith("NEXT:")).strip()
    item["next"] = [line[5:].strip() for line in lines if line.startswith("NEXT:")][:3]

def ask_later(question):
    st.session_state["pending"] = question

def show_next(item):
    # typed answers get questions from Gemini, saved ones get other saved ones
    if item["next"]:
        for number, question in enumerate(item["next"]):
            st.button(question, key=f"next{item['id']}_{number}", on_click=ask_later, args=(question,))
    elif item["question"] in QUERIES:
        asked = [old["question"] for old in st.session_state["history"]]
        for number, question in enumerate([q for q in QUERIES if q not in asked][:2]):
            st.button(question, key=f"more{item['id']}_{number}", on_click=add_saved, args=(question,))

def show_answer(item):
    rows, message = item["rows"], item["message"]
    if message and message.startswith(("ASK", "CANNOT")):
        st.write(message.split(":", 1)[-1].strip())
        return
    if message:
        st.warning(message if message.startswith("Gemini") else "I could not answer that safely. Try asking it another way.")
    elif rows.empty:
        st.write("No rows matched that question.")
    else:
        views = ["Sentence", "Chart", "Table"] if can_chart(rows) else ["Sentence", "Table"]
        key = f"view{item['id']}"
        if key not in st.session_state:
            st.session_state[key] = item["view"] if item["view"] in views else "Table"
        item["view"] = st.segmented_control("View as", views, key=key, label_visibility="collapsed") or item["view"]

        if item["view"] == "Chart" and can_chart(rows):
            show_chart(rows, item["id"])
        elif item["view"] == "Sentence":
            # ask Gemini once, then reuse the sentence
            if not item["sentence"]:
                try:
                    with st.spinner("Writing..."):
                        set_sentence(item, data_to_sentence(item["question"], rows))
                except Exception:
                    st.warning("Gemini could not write a sentence right now. Try the table.")
            if item["sentence"]:
                st.write(item["sentence"])
        else:
            show_table(rows)
    if item["sql"]:
        with st.expander("See the SQL"):
            st.code(item["sql"], language="sql")

# the whole chat as a markdown file
def chat_as_text():
    parts = ["# Grid demand chat"]
    for item in st.session_state["history"]:
        parts.append(f"## {item['question']}")
        if item["sentence"]:
            parts.append(item["sentence"])
        if item["message"]:
            parts.append(item["message"])
        if item["sql"] and item["sql"] != item["message"]:
            parts.append(f"```sql\n{item['sql']}\n```")
        if item["rows"] is not None:
            parts.append(f"```csv\n{item['rows'].to_csv(index=False)}```")
    return "\n\n".join(parts)

st.session_state.setdefault("history", [])
st.session_state.setdefault("count", 0)
st.session_state.setdefault("used", 0)

latest = query("""
select date, sum(energy_met_mu) as energy, sum(energy_shortage_mu) as shortage,
    arg_max(state, energy_met_mu) filter (where entity_type = 'state') as top_state
from fct_demand_daily
group by date
order by date desc
limit 1
""").iloc[0]

st.html(f"""<div class="banner">
<div><h1>⚡ India's electricity demand</h1><span>Latest day: {latest['date']:%d %B %Y}</span></div>
<div><span>Energy supplied</span><b>{latest['energy']:,.0f} MU</b></div>
<div><span>Top state</span><b>{latest['top_state']}</b></div>
<div><span>Shortage</span><b>{latest['shortage']:,.1f} MU</b></div>
</div>""")

# charts on the left, chat on the right
charts, chat = st.columns([2, 3], gap="medium")

with charts:
    st.markdown("##### Monthly energy, all India (MU)")
    st.line_chart(query(QUERIES["How has India's total demand changed month by month?"]), x="month", y="energy_mu", color=COLOR, x_label="", y_label="", height=170)
    st.markdown("##### Top 5 states, daily average (MU)")
    st.bar_chart(query(QUERIES["Which states use the most electricity per day?"]).head(5), x="state", y="avg_daily_mu", color=COLOR, sort=False, horizontal=True, x_label="", y_label="", height=190)

with chat:
    toolbar = st.container(horizontal=True, vertical_alignment="center")
    # keeps the messages above the input
    box = st.container()
    text = st.chat_input("Ask about the data", max_chars=200) or st.session_state.pop("pending", None)

    # a typed question goes to Gemini
    if text:
        if st.session_state["used"] >= LIMIT:
            st.warning("You have reached the limit of 10 questions for this visit.")
        else:
            st.session_state["used"] += 1
            try:
                with box, st.spinner("Thinking..."):
                    rows, sql, message = query_to_SQL_to_data(get_connection().cursor(), text)
            except Exception as e:
                rows, sql, message = None, None, f"Gemini is not available right now: {e}"
            # a refusal has no SQL to show
            if message and message.startswith(("ASK", "CANNOT")):
                sql = None
            add_to_history(text, rows, sql, message, "Sentence")

    history = st.session_state["history"]
    show_earlier = toolbar.toggle("Show earlier", value=True)
    with toolbar.popover("Suggested questions"):
        st.pills("Suggested questions", list(QUERIES), key="pick", on_change=add_saved_question, label_visibility="collapsed")

    # a new key for each question makes the box jump to the newest one
    messages = box.container(height=430, border=True, autoscroll=True, key=f"messages{st.session_state['count']}")
    with messages:
        if not history:
            st.caption("Type a question below or pick a suggested one.")
        for item in history if show_earlier else history[-1:]:
            with st.chat_message("user", avatar=":material/person:"):
                st.write(item["question"])
            with st.chat_message("assistant", avatar="⚡"):
                show_answer(item)
                if item is history[-1]:
                    show_next(item)

    # filled last so the file has the newest answer
    if history:
        toolbar.download_button("Save chat", chat_as_text(), file_name="grid-demand-chat.md", on_click="ignore")
        if toolbar.button("Clear"):
            st.session_state["history"] = []
            st.rerun()

st.caption("Data: Grid-Sentinel by Halcyon Vector, from NLDC / Grid-India reports. CC BY-SA 4.0.")