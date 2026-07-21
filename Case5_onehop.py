import sqlite3
from utils import sanitize


def get_user(login, cursor):
    clean_login = sanitize(login)
    query = "SELECT * FROM users WHERE login='" + clean_login + "'"
    cursor.execute(query)
    return cursor.fetchone()
