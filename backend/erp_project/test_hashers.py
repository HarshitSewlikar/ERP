from django.contrib.auth.hashers import PBKDF2PasswordHasher


class FastPBKDF2PasswordHasher(PBKDF2PasswordHasher):
    """Same algorithm and hash format as production, fewer iterations: for the test copy of the database only."""

    iterations = 1000
