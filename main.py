"""Auto-play loop for the Votee Wordle bot.

Run it:

    python main.py                  # play the word of the day
    python main.py --random         # play a seeded random word (default seed)
    python main.py --random 424242  # play a seeded random word with your seed

The bot opens with "SALET", filters its candidate list with each round of
feedback, and guesses up to 6 times, stopping as soon as every letter is correct.
"""

import sys

from api_client import daily_guess, random_guess
from solver import FIRST_GUESS, filter_words, is_solved, load_words, pick_guess

MAX_ATTEMPTS = 6
WORD_SIZE = 5


def format_feedback(feedback):
    """Render feedback as e.g.  s[absent] a[present] l[present] e[present] t[absent]."""
    return " ".join(f"{item['guess']}[{item['result']}]" for item in feedback)


def play(submit, size=WORD_SIZE):
    """Play one game. ``submit(word)`` sends a guess and returns the feedback list."""
    candidates = load_words(size=size)
    print(f"Loaded {len(candidates)} candidate words.\n")

    guess = FIRST_GUESS
    for attempt in range(1, MAX_ATTEMPTS + 1):
        feedback = submit(guess)
        print(f"Attempt {attempt}: {guess.upper()}")
        print(f"          {format_feedback(feedback)}")

        if is_solved(feedback):
            print(f"\nSolved! The word is '{guess.upper()}' in {attempt} attempt(s).")
            return guess

        candidates = filter_words(candidates, guess, feedback)
        print(f"          {len(candidates)} candidate(s) remain.\n")

        if not candidates:
            print("No candidates left — the word may not be in the list. Stopping.")
            return None

        guess = pick_guess(candidates)

    print(f"\nOut of attempts. Did not solve in {MAX_ATTEMPTS} guesses.")
    return None


def main():
    args = sys.argv[1:]

    if args and args[0] == "--random":
        seed = int(args[1]) if len(args) > 1 else 123456
        print(f"Playing RANDOM word (seed={seed})\n")
        play(lambda word: random_guess(word, seed, size=WORD_SIZE))
    else:
        print("Playing the DAILY word\n")
        play(lambda word: daily_guess(word, size=WORD_SIZE))


if __name__ == "__main__":
    main()
