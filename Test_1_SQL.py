from security import safe_execute

def search(username):
    return safe_execute(
        f"SELECT * FROM users WHERE username='{username}'"
    )
