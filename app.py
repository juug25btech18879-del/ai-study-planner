import sqlite3
import time
from datetime import date, timedelta
from html import escape
import pandas as pd
import streamlit as st
import database as db
import planner

st.set_page_config(page_title="AI Study Planner", page_icon="📚")
db.init()
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Urbanist:wght@400;600;700&display=swap');
.stApp {background: radial-gradient(circle at 15% 0%, #1f6f99 0%, transparent 45%), radial-gradient(circle at 90% 90%, #0d5a7a 0%, transparent 40%), #101c30; background-attachment: fixed;}
.stApp h1,.stApp h2,.stApp h3,.stApp p,.stApp label,.stApp input,.stApp .card {font-family: Urbanist, sans-serif;}
header[data-testid="stHeader"] {background: transparent;}
[data-testid="stMainBlockContainer"] {max-width: 720px;}
.card,[data-testid="stForm"],[data-testid="stExpander"] {background: rgba(255,255,255,.07) !important; border: 1px solid rgba(255,255,255,.14) !important; border-radius: 22px !important; backdrop-filter: blur(14px);}
.card {padding: 18px 20px; margin-bottom: 12px; color: #fff;}
.muted {color: #a9bccd; font-size: .9rem;}
.bar {background: rgba(0,0,0,.3); border-radius: 30px; height: 24px; margin: 8px 0;}
.bar div {background: linear-gradient(90deg,#e4f78a,#9fdcae); border-radius: 30px; height: 100%; min-width: 46px; color: #10202c; font-weight: 700; text-align: right; padding-right: 10px; line-height: 24px; font-size: .8rem;}
.tiles {display: grid; grid-template-columns: repeat(3,1fr); gap: 12px;}
.tiles .card {text-align: center;} .tiles b {display: block; font-size: 1.7rem;}
.row {display: flex; justify-content: space-between; align-items: center; gap: 10px;}
.pill {border-radius: 30px; padding: 4px 14px; font-size: .8rem; font-weight: 700;}
.High {background: #5b4fd6;} .Medium {background: #0f8f86;} .Low {background: #4a6075;}
.stButton button,[data-testid="stFormSubmitButton"] button {width: 100%; border: 0; border-radius: 30px; padding: .7rem 1rem; color: #10202c; background: linear-gradient(100deg,#dff08a,#7fbcb0 55%,#5c93c9);}
.stButton button p,[data-testid="stFormSubmitButton"] button p {font-weight: 700;}
.st-key-now button {background: linear-gradient(100deg,#8b2a78,#e0335f,#ff6a55); color: #fff;}
.clock {text-align: center; font-size: 4.5rem; font-weight: 700;}
</style>""", unsafe_allow_html=True)

def html(text):
    st.markdown(text, unsafe_allow_html=True)

def go(name):
    st.session_state.page = name

def bar(percent):
    html(f'<div class="bar"><div style="width:{percent}%">{percent}%</div></div>')

def due_text(due):
    days = (due - date.today()).days
    if days < 0:
        return "Overdue"
    return "Due today" if days == 0 else f"Due in {days} day{'s' if days > 1 else ''}"

def task_card(t):
    html(f'<div class="card row"><div><b>{escape(t["title"])}</b><div class="muted">{escape(t["subject"])}. {due_text(t["due"])}</div></div><span class="pill {t["priority"]}">{t["priority"]}</span></div>')

def set_done(task_id):
    db.run("UPDATE tasks SET done=1, completed_on=? WHERE id=?", (str(date.today()), task_id))

st.session_state.setdefault("page", "Home")
page = st.segmented_control("Menu", ["Home", "Focus", "Tasks", "Subjects", "Plan"],
                            key="page", label_visibility="collapsed") or "Home"
subjects, tasks = db.subjects(), db.tasks()
done = tasks[tasks["done"]]
pending = sorted(tasks[~tasks["done"]].to_dict("records"),
                 key=lambda t: planner.score(t, date.today()), reverse=True)

if page == "Home":
    percent = round(100 * len(done) / len(tasks)) if len(tasks) else 0
    hour = time.localtime().tm_hour
    greeting = "Good morning" if hour < 12 else "Good afternoon" if hour < 17 else "Good evening"
    html(f'<div class="card"><h2>{greeting} 👋</h2><div class="muted">Your overall progress</div>')
    bar(percent)
    html(f'<div class="muted">{len(done)} of {len(tasks)} tasks done</div>')

    dates = set(done["completed_on"].dropna())
    day = date.today() if str(date.today()) in dates else date.today() - timedelta(days=1)
    streak = 0
    while str(day) in dates:
        streak, day = streak + 1, day - timedelta(days=1)
    tiles = [("🎯", len(pending), "Pending"), ("📚", len(subjects), "Subjects"), ("🔥", streak, "Day streak")]
    html('<div class="tiles">' + "".join(f'<div class="card">{i}<b>{v}</b><span class="muted">{n}</span></div>' for i, v, n in tiles) + "</div>")

    left, right = st.columns(2)
    left.button("AI study plan", on_click=go, args=("Plan",))
    right.button("Study now", key="now", on_click=go, args=("Focus",))
    st.subheader("Upcoming tasks")
    for t in pending[:4]:
        task_card(t)
    if not pending:
        st.info("No pending tasks. Add one on the Tasks page.")

elif page == "Focus":
    if not pending:
        st.info("Add a task first, then start a focus session.")
        st.stop()
    names = {t["id"]: f'{t["subject"]}: {t["title"]}' for t in pending}
    task_id = st.selectbox("Current focus", list(names), format_func=names.get)
    minutes = st.select_slider("Session length (minutes)", [15, 25, 30, 45, 60], 30)
    state = st.session_state
    if state.get("minutes") != minutes:
        state.minutes, state.left, state.end = minutes, minutes * 60, None

    @st.fragment(run_every=1)
    def timer():
        left = max(state.end - time.time(), 0) if state.end else state.left
        total = minutes * 60
        bar(round(100 * (total - left) / total))
        m, s = divmod(int(left + 0.99), 60)
        html(f'<div class="card clock">{m:02}:{s:02}</div>')
        a, b = st.columns(2)
        if a.button("Pause" if state.end else "Start", disabled=left == 0):
            state.left = left
            state.end = None if state.end else time.time() + left
            st.rerun(scope="fragment")
        if b.button("Reset"):
            state.left, state.end = total, None
            st.rerun(scope="fragment")
        if left == 0:
            st.success("Session complete. Take a short break.")

    timer()
    st.button("Mark task as done", on_click=set_done, args=(task_id,))

elif page == "Subjects":
    with st.form("subject", clear_on_submit=True):
        name = st.text_input("Subject name").strip()
        if st.form_submit_button("Add subject") and name:
            try:
                db.run("INSERT INTO subjects (name) VALUES (?)", (name,))
                st.rerun()
            except sqlite3.IntegrityError:
                st.error("That subject already exists.")
    for row in subjects.itertuples():
        count = int((tasks["subject_id"] == row.id).sum())
        left, right = st.columns([4, 1], vertical_alignment="center")
        left.markdown(f'<div class="card"><b>{escape(row.name)}</b><div class="muted">Tasks: {count}</div></div>', unsafe_allow_html=True)
        if right.button("Delete", key=f"del{row.id}", help="Also deletes its tasks"):
            db.run("DELETE FROM subjects WHERE id = ?", (row.id,))
            st.rerun()

elif page == "Tasks":
    if subjects.empty:
        st.info("Add a subject first on the Subjects page.")
        st.stop()
    ids = dict(zip(subjects["name"], subjects["id"]))
    with st.form("task", clear_on_submit=True):
        title = st.text_input("What do you want to study?").strip()
        left, right = st.columns(2)
        subject = left.selectbox("Subject", list(ids))
        kind = right.selectbox("Type", ["Topic", "Assignment", "Exam"])
        due = left.date_input("Deadline", date.today() + timedelta(days=7))
        priority = right.selectbox("Priority", list(planner.WEIGHT))
        effort = left.number_input("Estimated hours", 0.5, 100.0, 2.0, 0.5)
        if st.form_submit_button("Add task") and title:
            db.run("INSERT INTO tasks (subject_id, title, kind, due, priority, hours) VALUES (?,?,?,?,?,?)",
                   (int(ids[subject]), title, kind, str(due), priority, effort))
            st.rerun()

    if not tasks.empty:
        st.subheader("Edit your tasks")
        table = tasks.set_index("id")[["done", "title", "subject", "due", "priority", "hours"]]
        table["delete"] = False
        version = st.session_state.get("version", 0)
        edited = st.data_editor(table, key=f"editor{version}", hide_index=True, disabled=["subject"],
            column_config={
                "due": st.column_config.DateColumn("due", required=True),
                "title": st.column_config.TextColumn("title", required=True),
                "priority": st.column_config.SelectboxColumn("priority", options=list(planner.WEIGHT), required=True),
                "hours": st.column_config.NumberColumn("hours", min_value=0.5, step=0.5, required=True)})
        if st.button("Save changes"):
            old = tasks.set_index("id")["completed_on"]
            for task_id, r in edited.iterrows():
                if r["delete"]:
                    db.run("DELETE FROM tasks WHERE id = ?", (int(task_id),))
                    continue
                completed = None
                if r["done"]:
                    completed = old[task_id] if pd.notna(old[task_id]) else str(date.today())
                db.run("UPDATE tasks SET done=?, title=?, due=?, priority=?, hours=?, completed_on=? WHERE id=?",
                       (int(r["done"]), r["title"], str(r["due"]), r["priority"], float(r["hours"]), completed, int(task_id)))
            st.session_state.version = version + 1
            st.rerun()

else:
    hours = st.slider("Available hours per day", 0.5, 10.0, 2.0, 0.5)
    plan = planner.timetable(tasks, hours)
    if not plan:
        st.info("Add a pending task to build your schedule.")
        st.stop()
    plan = pd.DataFrame(plan)
    for day, rows in plan.groupby("Date"):
        items = "".join(f'<div class="row"><span>{escape(r.Subject)}: {escape(r.Task)}</span><span class="muted">{r.Hours:g} h</span></div>' for r in rows.itertuples())
        html(f'<div class="card"><b>{day.strftime("%A, %d %B")}</b>{items}</div>')
    st.download_button("Download as CSV", plan.to_csv(index=False), "timetable.csv")
