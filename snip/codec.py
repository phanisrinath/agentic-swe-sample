"""Short-code generation (SPEC §6.2, TD-001).

Random codes over a 64-symbol URL-safe alphabet. Stateless: uniqueness is the
caller's job, enforced by the primary-key insert-and-retry loop in app.py.
"""

import secrets

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"


def new_code(n=6):
    """Return a random n-character URL-safe code."""
    return "".join(secrets.choice(ALPHABET) for _ in range(n))
