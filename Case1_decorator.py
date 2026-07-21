from flask import Flask, request
import hashlib

app = Flask(__name__)


@app.route("/hash")
def hash_endpoint():
    token = request.args.get("token")
    return hashlib.md5(token.encode()).hexdigest()
