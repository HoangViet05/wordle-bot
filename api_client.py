"""Thin client for the Votee Wordle API.

Two endpoints are exposed:

* ``daily_guess(word)``        -> GET /daily   (one secret word per day)
* ``random_guess(word, seed)`` -> GET /random  (seed lets us play many words)

Each call returns the API's JSON feedback list, e.g.::

    [{"slot": 0, "guess": "s", "result": "absent"},
     {"slot": 1, "guess": "a", "result": "present"},
     ...]

``result`` is one of: "correct" / "completed" (right letter, right place),
"present" (letter in word, wrong place) or "absent" (letter not in word).
"""

import requests

BASE_URL = "https://wordle.votee.dev:8000"
TIMEOUT = 15  # seconds


def daily_guess(word, size=5):
    """Submit ``word`` against the word-of-the-day and return the feedback list."""
    resp = requests.get(
        f"{BASE_URL}/daily",
        params={"guess": word, "size": size},
        timeout=TIMEOUT,
    )
    resp.raise_for_status()
    return resp.json()


def random_guess(word, seed, size=5):
    """Submit ``word`` against a seeded random word and return the feedback list.

    The same ``seed`` always maps to the same secret word, so a fixed seed lets
    us play a full game (multiple guesses) against one target.
    """
    resp = requests.get(
        f"{BASE_URL}/random",
        params={"guess": word, "size": size, "seed": seed},
        timeout=TIMEOUT,
    )
    resp.raise_for_status()
    return resp.json()
