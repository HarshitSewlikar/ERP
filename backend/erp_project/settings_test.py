"""Test settings: the suite runs on the test copy of the training database (decision D3), never the review one."""

from .settings import *  # noqa: F403
from .settings import DATABASES, env

DATABASES["default"]["NAME"] = env("DB_TEST_NAME", "erp_training_demo_test")
if not DATABASES["default"]["NAME"].endswith("_test"):
    raise RuntimeError("Tests must run on a database whose name ends in _test (decision D3).")

# High enough not to interfere; the throttling tests set their own rates.
LOGIN_THROTTLE_RATES = {
    "login_ip": "1000/min",
    "login_account": "1000/min",
    "token_refresh": "1000/min",
    "password_change": "1000/min",
}

# PBKDF2 as in production, with fewer iterations (conftest re-hashes the training users' known password once).
PASSWORD_HASHERS = ["erp_project.test_hashers.FastPBKDF2PasswordHasher"]
