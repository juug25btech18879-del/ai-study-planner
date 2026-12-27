from datetime import date, timedelta

WEIGHT = {"High": 3, "Medium": 2, "Low": 1}

def score(task, day):
    """Higher means study it sooner: important and close to the deadline."""
    days_left = max((task["due"] - day).days, 0)
    overdue_bonus = 10 if task["due"] < day else 0
    return WEIGHT[task["priority"]] / (days_left + 1) + overdue_bonus

def timetable(tasks, hours_per_day, days=7):
    pending = tasks[~tasks["done"]].to_dict("records")
    left = {t["id"]: t["hours"] for t in pending}
    plan = []
    for offset in range(days):
        day = date.today() + timedelta(days=offset)
        free = hours_per_day
        while free > 0:
            open_tasks = [t for t in pending if left[t["id"]] > 0]
            if not open_tasks:
                return plan
            task = max(open_tasks, key=lambda t: score(t, day))
            block = min(1, free, left[task["id"]])
            plan.append({"Date": day, "Subject": task["subject"],
                         "Task": task["title"], "Hours": block})
            left[task["id"]] -= block
            free -= block
    return plan

def suggestions(tasks, count=3):
    today = date.today()
    pending = tasks[~tasks["done"]].to_dict("records")
    best = sorted(pending, key=lambda t: score(t, today), reverse=True)[:count]
    result = []
    for t in best:
        days = (t["due"] - today).days
        when = "overdue" if days < 0 else "due today" if days == 0 else f"due in {days} day(s)"
        result.append(f"**{t['subject']}: {t['title']}** ({t['priority']} priority, {when})")
    return result
