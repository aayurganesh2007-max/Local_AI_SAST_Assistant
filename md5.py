import hashlib


def hash_token(token):
    return hashlib.md5(token.encode()).hexdigest()
