import hashlib
from utils import escape_sql


def build_query(user_input):
    safe_input = escape_sql(user_input)
    checksum = hashlib.md5(safe_input.encode()).hexdigest()
    return f"SELECT * FROM logs WHERE input='{safe_input}' AND checksum='{checksum}'"
