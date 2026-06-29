"""Wordle solving logic: word list management, feedback filtering and scoring.

Strategy
--------
1. Keep a list of candidate 5-letter words (downloaded once, then cached).
2. After each guess, the API returns per-slot feedback. We turn that feedback
   into constraints and drop every candidate that violates them. Repeated
   letters are handled with letter *counts* (lower/upper bounds), not just
   "letter is somewhere in the word".
3. Pick the next guess as the remaining candidate with the best
   letter-frequency score, so each guess tends to reveal the most information.

The opening guess is always "SALET" (a strong, well-known starter).
"""

import os
from collections import Counter

import requests

WORDS_URL = "https://raw.githubusercontent.com/tabatkins/wordle-list/main/words"
WORDS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "words.txt")

FIRST_GUESS = "salet"

# "completed" is this API's name for "right letter, right place". We also accept
# "correct" so the solver keeps working if the API ever uses the classic term.
CORRECT = {"completed", "correct"}


def load_words(size=5):
    """Return the list of lowercase words of ``size`` letters.

    Downloads the word list on first run and caches it to ``words.txt`` so later
    runs work offline.
    """
    if not os.path.exists(WORDS_FILE):
        print(f"Downloading word list from {WORDS_URL} ...")
        resp = requests.get(WORDS_URL, timeout=30)
        resp.raise_for_status()
        with open(WORDS_FILE, "w", encoding="utf-8") as f:
            f.write(resp.text)
        print(f"Saved word list to {WORDS_FILE}")

    with open(WORDS_FILE, encoding="utf-8") as f:
        words = [line.strip().lower() for line in f if line.strip()]

    # Keep only words of the right length made of plain a-z letters.
    return [w for w in words if len(w) == size and w.isalpha()]


def matches(word, guess, feedback):
    """Return True if ``word`` is consistent with the ``feedback`` for ``guess``.

    Constraints are derived per slot and, for repeated letters, per letter count:

    * completed at slot i -> word[i] must equal the letter
    * present   at slot i -> word[i] must NOT equal the letter (it sits elsewhere)
    * absent    at slot i -> word[i] must NOT equal the letter
    * For every letter, the number of completed+present occurrences is a lower
      bound on how many times it appears in the answer. If the letter also got an
      "absent" anywhere in this guess, that lower bound is also the exact count
      (an upper bound), because the extra copies were marked absent.
    """
    min_counts = Counter()      # letter -> at least this many in the answer
    capped = {}                 # letter -> exact count, when an upper bound is known

    for item in feedback:
        i = item["slot"]
        letter = item["guess"]
        result = item["result"]

        if result in CORRECT:
            if word[i] != letter:
                return False
            min_counts[letter] += 1
        elif result == "present":
            if word[i] == letter:
                return False  # present means it's NOT in this slot
            min_counts[letter] += 1
        elif result == "absent":
            if word[i] == letter:
                return False
            # This letter is fully accounted for by its non-absent copies.
            capped[letter] = capped.get(letter, 0)

    word_counts = Counter(word)

    # Lower bounds: the answer must contain at least this many of each letter.
    for letter, need in min_counts.items():
        if word_counts[letter] < need:
            return False

    # Upper bounds: for letters that received an "absent", the exact count is the
    # number of non-absent (completed/present) occurrences.
    for letter in capped:
        if word_counts[letter] != min_counts[letter]:
            return False

    return True


def filter_words(candidates, guess, feedback):
    """Drop every candidate that is inconsistent with the latest feedback."""
    return [w for w in candidates if matches(w, guess, feedback)]


def score_words(candidates):
    """Map each candidate to a letter-frequency score.

    Frequencies are counted once per word (using each word's *distinct* letters)
    so common letters aren't over-counted, and a word's score is the sum of the
    frequencies of its unique letters. This favors guesses that cover the most
    common still-possible letters.
    """
    freq = Counter()
    for word in candidates:
        for letter in set(word):
            freq[letter] += 1

    scores = {}
    for word in candidates:
        scores[word] = sum(freq[letter] for letter in set(word))
    return scores


def pick_guess(candidates):
    """Return the best next guess from the remaining ``candidates``."""
    if not candidates:
        return None
    scores = score_words(candidates)
    return max(candidates, key=lambda w: scores[w])


def is_solved(feedback):
    """True when every slot in the feedback is correct."""
    return all(item["result"] in CORRECT for item in feedback)
