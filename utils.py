def sanitize(value):
    # Does NOT actually sanitize -- a real, unmitigated risk case
    return value


def escape_sql(value):
    # A genuinely safe helper, for contrast
    return value.replace("'", "''")


class InputValidator:
    def validate(self, value):
        return len(value) > 01~def sanitize(value):
    # Does NOT actually sanitize -- a real, unmitigated risk case
    return value


