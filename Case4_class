import hashlib


class UserAuth:
    def __init__(self, db):
        self.db = db

    def hash_password(self, pwd):
        return hashlib.md5(pwd.encode()).hexdigest()

    def verify(self, pwd, stored_hash):
        return self.hash_password(pwd) == stored_hash


class SessionManager:
    def create_session(self, user_id):
        return {"user_id": user_id, "active": True}
