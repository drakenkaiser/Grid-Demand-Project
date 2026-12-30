<div align="center">

# ⚡ India Grid Demand

**Conversational analytics: ask your data a question, get an answer you can check.**

Built on India's daily electricity demand.

![Python](https://img.shields.io/badge/Python-3.13-123456?logo=python&logoColor=white)
![DuckDB](https://img.shields.io/badge/DuckDB-2.0-123456?logo=duckdb&logoColor=white)
![dbt](https://img.shields.io/badge/dbt-1.12-123456?logo=dbt&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.69-123456?logo=streamlit&logoColor=white)
![Gemini](https://img.shields.io/badge/Gemini-API-123456?logo=googlegemini&logoColor=white)

[Why](#-why-conversational-analytics) · [Features](#-what-you-can-do) · [How it works](#-how-it-works) · [Run it](#-run-it-yourself) · [Limits](#-honest-limits)

![App screenshot](https://github.com/drakenkaiser/Grid-Demand-Project/blob/main/docs/Screenshot.png)

</div>

---

## 💬 Why conversational analytics?

🚧 **Most people with questions don't write SQL.** They wait for someone to build a report, or settle for a dashboard that answers only what it was built for.

🔄 **Every new question starts that wait again.** "Which state used the most?" leads to "and during summer?", and each one is another request.

🗣️ **Conversational AI changes how we ask.** You type the question the way you would say it. The AI turns it into a query, and you get a sentence, a chart or a table.

🤝 **That helps both sides.** More people can explore data themselves, and analysts can spend more time on the harder problems.

🔍 **It only works if you can trust it.** AI can be wrong, so this project shows the SQL, checks typed queries before running them, and says when it cannot answer.

⚡ **The example here is India's power grid,** using daily electricity demand by state.

## ✨ What you can do

| | Feature | What you get |
|---|---|---|
| 💬 | **Chat with the data** | Ask in plain English |
| 🔀 | **Pick your view** | A sentence, a chart or a table |
| 📊 | **Change the chart** | Bar, line or pie, where the result suits it |
| 💡 | **Keep exploring** | Suggested questions and follow-ups |
| 🧾 | **Check the work** | The SQL behind each data answer |
| 💾 | **Save the chat** | Questions, answers, SQL and data in one Markdown file |

## 🙋 Try asking

- 🗓️ *What was Delhi's peak demand on 5 May 2024?*
- 🏆 *Top 5 states by energy used in 2025?*
- 🗺️ *Compare the five regions' average daily energy in 2025.*
- 🧠 *For each year, which 3 states used the most energy?*

## 🛠️ How it works

```mermaid
flowchart LR
    A[📄 Daily CSV] --> B[🧱 dbt<br/>clean and test] --> C[(🦆 DuckDB)]
    Q[🙋 Your question] --> G[🤖 Gemini<br/>writes SQL] --> S[🛡️ Safety checks] --> C
    C --> U[🖥️ Sentence, chart or table]
```

1. 🧹 **Prepare.** dbt turns over 100,000 daily records into daily and monthly tables, with data tests.
2. 🗂️ **Describe.** Gemini receives the column names, their meanings and the state names.
3. ✍️ **Write.** It returns one query, or asks you to be clearer, or says it cannot answer.
4. 🛡️ **Check and run.** A failed query gets one retry with the error message.
5. 🗣️ **Explain.** For a sentence answer, up to 20 result rows go back to Gemini.

## 🛡️ Guardrails for AI-written SQL

- ✅ Only a single `SELECT` runs
- 🔒 The database is read-only
- 🚫 SQL cannot reach files or the network, and that setting is locked
- ⏱️ A slow query is stopped after 3 seconds

## 🚀 Run it yourself

You need [uv](https://docs.astral.sh/uv/) and a [Gemini API key](https://aistudio.google.com/apikey).

**1. Get the code**

```bash
git clone <your-repo-url>
cd <repo-folder>
uv sync
```

**2. Download the data**

```bash
mkdir -p data
curl -sSfL -o data/study3_states.csv https://raw.githubusercontent.com/HalcyonVector/Grid-Sentinel/main/Dataset/study3_states.csv
```

**3. Build and test the tables**

```bash
cd dbt
uv run dbt build --profiles-dir .
cd ..
```

**4. Add your key** in `.streamlit/secrets.toml`

```toml
GEMINI_API_KEY = "your-key"
```

**5. Start**

```bash
uv run streamlit run app.py
```

> 💡 Stop the app before running `dbt build` again. The open app locks the database.

## 📁 Project layout

```
├── app.py            # 🖥️ the web page
├── gemini_check.py   # 🤖 question to SQL, checks and sentences
├── queries.py        # 💡 SQL for the suggested questions
├── dbt/              # 🧱 models, tests and entity types
└── .streamlit/       # 🎨 theme (your key stays out of git)
```

## 🧭 Honest limits

- 🧠 Each question is answered on its own, with no memory of earlier ones
- 🤖 AI-written queries can be wrong, so check the SQL for anything important
- 🔮 No forecasts and no explanation of causes
- 🔟 10 typed questions per visit
- 🔄 The chat clears on reload, and data updates only when you download it again

## 🗺️ Next

- [ ] Daily data refresh with GitHub Actions
- [ ] A hosted demo
- [ ] A set of test questions

## 📏 Units

**MU** is million units (1 MU = 1 GWh), a measure of energy. **MW** is megawatts, a measure of power.

## 🙏 Data

[Grid-Sentinel](https://github.com/HalcyonVector/Grid-Sentinel) by Halcyon Vector, compiled from NLDC / Grid-India reports. The data is licensed CC BY-SA 4.0.

---

<div align="center">

⭐ **If this helped you, a star is appreciated.**

</div>