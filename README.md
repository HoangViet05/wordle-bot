# 🟩 Wordle Solver Bot

A bot that plays [Wordle](https://wordle.votee.dev:8000/) automatically through the
Votee Wordle API. It opens with **SALET**, filters its candidate word list from each
round of feedback (handling repeated letters correctly), and picks the next guess by
letter-frequency score — solving most words in 3–5 guesses.

Comes with both a **command-line** runner and a **Streamlit web UI** styled like the
real Wordle game.

![mode](https://img.shields.io/badge/python-3.9%2B-blue) ![license](https://img.shields.io/badge/license-MIT-green)

## ✨ Features

- 🤖 **Auto-play** up to 6 guesses against the Votee Wordle API.
- 📅 **Daily mode** — solve the word of the day.
- 🎲 **Random mode** — use a seed to play many different words; roll a new seed anytime.
- 🧠 **Smart solving** — letter-count constraints (lower/upper bounds) handle repeated
  letters; next guess chosen by letter-frequency information gain.
- 💾 **Offline word list** — downloaded once on first run, then cached locally.
- 🖥️ **Wordle-style UI** — animated 5×6 grid with green / yellow / gray tiles.

## 📂 Project structure

```
.
├── api_client.py      # API calls: daily_guess(word) and random_guess(word, seed)
├── solver.py          # Word list, feedback filtering, frequency scoring
├── main.py            # Command-line auto-play loop
├── app.py             # Streamlit web UI
├── requirements.txt
├── .gitignore
├── LICENSE
└── README.md
```

## 🚀 Getting started

### 1. Clone and install

```bash
git clone https://github.com/<your-username>/wordle-solver-bot.git
cd wordle-solver-bot
pip install -r requirements.txt
```

(Recommended: create a virtual environment first with `python -m venv .venv` and
activate it.)

### 2. Run the command-line bot

```bash
python main.py                  # play the word of the day
python main.py --random         # play a seeded random word (default seed 123456)
python main.py --random 999     # play a seeded random word with your own seed
```

Example output:

```
Attempt 1: SALET
          s[absent] a[present] l[present] e[present] t[absent]
          135 candidate(s) remain.
...
Solved! The word is 'GLADE' in 4 attempt(s).
```

### 3. Run the web UI

```bash
streamlit run app.py
```

Then open http://localhost:8501. Choose **Daily** or **Random**, roll a seed if you
like, and hit **▶ Start** to watch the bot fill the board.

## 🔌 API reference

The bot uses the Votee Wordle API at `https://wordle.votee.dev:8000`:

| Endpoint | Purpose |
| --- | --- |
| `GET /daily?guess=water&size=5` | Guess the word of the day (one word per day) |
| `GET /random?guess=water&size=5&seed=123456` | Guess a seeded word (many words per day) |

Response is a per-slot feedback list:

```json
[{"slot":0,"guess":"w","result":"absent"},
 {"slot":1,"guess":"a","result":"present"},
 {"slot":2,"guess":"t","result":"correct"}]
```

`result` is `correct`/`completed` (right letter, right place), `present` (in the word,
wrong place), or `absent` (not in the word).

## 🧩 How the solver works

1. **Candidates** — start from every 5-letter word in the
   [tabatkins/wordle-list](https://github.com/tabatkins/wordle-list).
2. **Filter** — after each guess, keep only words consistent with the feedback.
   Repeated letters use counts: `correct + present` occurrences give a *lower bound*
   on how many times a letter appears; an `absent` on that letter pins the *exact*
   count.
3. **Score** — rank remaining candidates by the summed frequency of their distinct
   letters and guess the highest-scoring one.

## 📜 License

[MIT](LICENSE)
