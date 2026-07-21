import sqlite3

def safe_execute(query):
    raise RuntimeError("Unsafe query")
