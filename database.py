import sqlite3
from contextlib import closing
import pandas as pd

DB = "study.db"

def run(sql, params=()):
    with closing(sqlite3.connect(DB)) as con, con:
        con.execute("PRAGMA foreign_keys = ON")
        con.execute(sql, params)

def init():
    run("CREATE TABLE IF NOT EXISTS subjects (id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL)")
    run("""CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY,
        subject_id INTEGER NOT NULL REFERENCES subjects(id) ON DELETE CASCADE,
        title TEXT NOT NULL, kind TEXT, due TEXT, priority TEXT, hours REAL,
        done INTEGER DEFAULT 0, completed_on TEXT)""")

def subjects():
    with closing(sqlite3.connect(DB)) as con:
        return pd.read_sql("SELECT * FROM subjects ORDER BY name", con)

def tasks():
    with closing(sqlite3.connect(DB)) as con:
        df = pd.read_sql("""SELECT t.*, s.name AS subject FROM tasks t
            JOIN subjects s ON s.id = t.subject_id ORDER BY due""", con)
    df["due"] = pd.to_datetime(df["due"]).dt.date
    df["done"] = df["done"].astype(bool)
    return df
