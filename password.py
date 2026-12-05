from collections import Counter

MIN_LENGTH = 8
MAX_REPEATS = 2
SPECIAL_CHARACTERS = "!@#$%^&*()"


class User:
    def __init__(self, name, lastname, age, username, password):
        self.name = name
        self.lastname = lastname
        self.age = age
        self.username = username
        self.password = password


def password_validator(user):
    """Return True if the user's password meets all requirements, else False."""
    password = user.password


    if not isinstance(password, str):
        return False

    if len(password) < MIN_LENGTH:
        return False

    if not any(ch.isupper() for ch in password):
        return False

    if not any(ch.islower() for ch in password):
        return False

    if not any(ch.isdigit() for ch in password):
        return False

    if not any(ch in SPECIAL_CHARACTERS for ch in password):
        return False

    if max(Counter(password).values()) > MAX_REPEATS:
        return False

    lowered = password.lower()
    for item in (user.name, user.lastname, user.age):
        text = "" if item is None else str(item).strip().lower()
        if text and text in lowered:
            return False

    return True
