"""Streamlit UI for the Votee Wordle bot.

A Wordle-style 5x6 board where the bot plays automatically:

* Pick a mode: Daily (word of the day) or Random (seeded word).
* In Random mode, roll a new seed to play a different word each time.
* Hit Start and watch the bot fill the board, colored like real Wordle
  (green = correct spot, yellow = right letter wrong spot, gray = absent).

Run:  streamlit run app.py
"""

import random
import time

import streamlit as st

from api_client import daily_guess, random_guess
from solver import FIRST_GUESS, filter_words, is_solved, load_words, pick_guess

MAX_ATTEMPTS = 6
WORD_SIZE = 5

# Wordle tile colors.
GREEN = "#6aaa64"   # correct / completed
YELLOW = "#c9b458"  # present
GRAY = "#787c7e"    # absent
EMPTY_BORDER = "#d3d6da"

CORRECT = {"completed", "correct"}


# --------------------------------------------------------------------------- #
# Rendering
# --------------------------------------------------------------------------- #
def _tile(letter="", color=None, border=EMPTY_BORDER, text_color="#ffffff"):
    bg = color if color else "#ffffff"
    border_style = f"2px solid {color or border}"
    return (
        f'<div style="width:58px;height:58px;display:flex;align-items:center;'
        f'justify-content:center;font-size:30px;font-weight:700;text-transform:uppercase;'
        f'background:{bg};border:{border_style};color:{text_color};'
        f'border-radius:4px;box-sizing:border-box;">{letter}</div>'
    )


def _color_for(result):
    if result in CORRECT:
        return GREEN
    if result == "present":
        return YELLOW
    return GRAY


def render_board(rounds):
    """Render a 6x5 board from a list of completed (guess, feedback) rounds."""
    rows_html = []
    for r in range(MAX_ATTEMPTS):
        tiles = []
        if r < len(rounds):
            _, feedback = rounds[r]
            for item in sorted(feedback, key=lambda x: x["slot"]):
                tiles.append(_tile(item["guess"], color=_color_for(item["result"])))
        else:
            tiles = [_tile() for _ in range(WORD_SIZE)]
        rows_html.append(
            f'<div style="display:flex;gap:6px;justify-content:center;">{"".join(tiles)}</div>'
        )
    board = (
        '<div style="display:flex;flex-direction:column;gap:6px;align-items:center;">'
        + "".join(rows_html)
        + "</div>"
    )
    st.markdown(board, unsafe_allow_html=True)


# --------------------------------------------------------------------------- #
# Bot play (generator so the board can animate row by row)
# --------------------------------------------------------------------------- #
def play_rounds(submit):
    """Yield (rounds_so_far, status) after each guess.

    ``status`` is one of "playing", "solved", "exhausted", "no_candidates".
    """
    candidates = load_words(size=WORD_SIZE)
    rounds = []
    guess = FIRST_GUESS

    for attempt in range(1, MAX_ATTEMPTS + 1):
        feedback = submit(guess)
        rounds.append((guess, feedback))

        if is_solved(feedback):
            yield rounds, "solved"
            return

        candidates = filter_words(candidates, guess, feedback)
        if not candidates:
            yield rounds, "no_candidates"
            return

        guess = pick_guess(candidates)
        if attempt < MAX_ATTEMPTS:
            yield rounds, "playing"

    yield rounds, "exhausted"


# --------------------------------------------------------------------------- #
# App
# --------------------------------------------------------------------------- #
st.set_page_config(page_title="Wordle Bot", page_icon="🟩", layout="centered")

if "seed" not in st.session_state:
    st.session_state.seed = random.randint(0, 999999)

st.title("🟩 Wordle Solver Bot")
st.caption("The bot opens with **SALET**, then filters its word list from each "
           "round of feedback. Up to 6 guesses.")

mode = st.segmented_control(
    "Mode", ["Daily", "Random"], default="Daily", selection_mode="single"
) or "Daily"

if mode == "Random":
    col_seed, col_roll = st.columns([3, 1])
    with col_seed:
        st.session_state.seed = st.number_input(
            "Seed", min_value=0, max_value=999999,
            value=int(st.session_state.seed), step=1,
        )
    with col_roll:
        st.write("")  # spacer to align the button with the input
        st.write("")
        if st.button("🎲 Random seed", use_container_width=True):
            st.session_state.seed = random.randint(0, 999999)
            st.rerun()

start = st.button("▶ Start", type="primary", use_container_width=True)

st.divider()
board_area = st.empty()
status_area = st.empty()

if start:
    if mode == "Random":
        seed = int(st.session_state.seed)
        submit = lambda word: random_guess(word, seed, size=WORD_SIZE)
        status_area.info(f"Playing **Random** word (seed = {seed})")
    else:
        submit = lambda word: daily_guess(word, size=WORD_SIZE)
        status_area.info("Playing the **Daily** word")

    try:
        final_rounds, final_status = [], "playing"
        for rounds, status in play_rounds(submit):
            with board_area.container():
                render_board(rounds)
            final_rounds, final_status = rounds, status
            time.sleep(0.5)  # let each row land before the next

        word = final_rounds[-1][0].upper() if final_rounds else "?"
        if final_status == "solved":
            status_area.success(f"Solved **{word}** in {len(final_rounds)} attempt(s)! 🎉")
        elif final_status == "exhausted":
            status_area.error(f"Out of guesses after {len(final_rounds)} attempts.")
        elif final_status == "no_candidates":
            status_area.warning("No candidates left — the word may not be in the list.")
    except Exception as exc:  # surface API/network errors in the UI
        status_area.error(f"Something went wrong: {exc}")
else:
    # Show an empty board before the first run.
    with board_area.container():
        render_board([])
