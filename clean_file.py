import hashlib
import bcrypt


def hash_password(pwd):
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(pwd.encode(), salt)


def compute_checksum(data):
    # sha256 used correctly for integrity checking, not security-sensitive hashing
    return hashlib.sha256(data).hexdigest()


def get_user(login, cursor):
    # parameterized query, not string concatenation
    cursor.execute("SELECT * FROM users WHERE login = ?", (login,))
    return cursor.fetchone()
