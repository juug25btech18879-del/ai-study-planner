# 📚 AI Study Planner

A web app that helps students plan study sessions, manage deadlines and track progress. Built with Python and Streamlit.

## ✨ Features

- **Dashboard:** overall progress, pending tasks, subject count and study streak
- **Task manager:** topics, assignments and exams with deadlines and priorities
- **Study suggestions:** ranks tasks so you know what to study next
- **Timetable:** builds a 7-day schedule from your available hours, with CSV download
- **Focus timer:** 15 to 60 minute study sessions
- **Dark glass-style interface**

## 🧠 How suggestions work

Suggestions are rule-based. Each pending task gets a score from its priority (High 3, Medium 2, Low 1) divided by the days left until its deadline plus one. Overdue tasks get a large boost. No external AI service or API key is needed.

## 🛠️ Tech stack

Python, Streamlit, SQLite, Pandas

## 🚀 Getting started

You need Python 3.10 or newer.

```bash
git clone https://github.com/juug25btech18879-del/ai-study-planner.git
cd ai-study-planner
python -m venv venv
venv\Scripts\activate        # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## 📁 Project structure

| File | Purpose |
|---|---|
| `app.py` | User interface |
| `database.py` | SQLite storage |
| `planner.py` | Scoring, suggestions and timetable |
| `.streamlit/config.toml` | Theme colours |

## 🗺️ Roadmap

- [ ] AI-generated study plans from a goal
- [ ] Document upload
- [ ] User accounts
- [ ] Live deployment