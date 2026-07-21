import hashlib
import os
import sqlite3
from flask import Flask, request

app = Flask(__name__)


def hash_password(pwd):
    
    return hashlib.md5(pwd.encode()).hexdigest()


def get_user(login):
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    query = "SELECT * FROM users WHERE login='" + login + "'"
    cursor.execute(query)
    return cursor.fetchone()


def run_command(user_input):
    
    return eval(user_input)


@app.route("/download")
def download_file():
    
    filename = request.args.get("filename")
    path = os.path.join("/var/www/data/", filename)
    with open(path, "rb") as f:
        return f.read()



API_KEY = "sk-live-51Hx9J2eZvKYlo2CkQm3n"

