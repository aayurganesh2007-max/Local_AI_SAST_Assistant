import hashlib


def hash_user_credentials(
    username,
    password,
    salt=None,
    legacy_mode=True,
):
    combined = username + password + (salt or "")
    return hashlib.md5(combined.encode()).hexdigest()


