# mcq-practice-quiz-builder

A Claude skill that turns sample questions, an old practice test, or a list of units/topics into a single-page interactive multiple-choice practice quiz, where every answer choice comes with an explanation.

Open [`examples/physics-sample-quiz.html`](examples/physics-sample-quiz.html) in a browser to see the result.

![A practice quiz in progress, showing a question with five answer choices, the numbered question grid and the score](docs/quiz-screenshot.png)

## What the quiz page does

- Shows one question at a time with lettered answer buttons (A–E), and optional line graphs drawn from data
- Checks the answer instantly, then explains **every** choice: the worked solution for the correct one, and the specific mistake behind each wrong one
- **Redo this question** button for misclicks
- SAT-style **flag icon** next to the question number (or press F) to mark questions to revisit, with a **Show only flagged** filter; flagged questions get an orange dot in the grid
- Numbered question grid colored by result, plus **Next unanswered**, **Show only missed**, **Retry missed** and **Start over**
- Running score and a per-topic breakdown
- Keyboard shortcuts: ← / → to move between questions, A–E to answer, F to flag
- Saves progress in the browser's local storage
- One self-contained HTML file, with light and dark themes

After you answer, the correct choice turns green and yours turns red if it was wrong. Each choice then shows why it is right, or which mistake leads to it:

![Answer explanations after a wrong answer: the correct choice is marked green with its worked reasoning, the chosen wrong answer is marked red, and every other choice explains the mistake behind it](docs/answer-explanations.png)

## Repository layout

```
practice-quiz-builder/          # the skill folder (zip this to install it)
  SKILL.md                      # instructions Claude follows
  assets/template.html          # quiz page template
  scripts/build_quiz.py         # validates questions and builds the page
examples/
  physics-sample-questions.json # 12 sample questions in the input format
  physics-sample-quiz.html      # the page built from them
```

## Installing the skill in Claude

1. Zip the `practice-quiz-builder/` folder so `SKILL.md` sits inside a top-level `practice-quiz-builder` folder:
   ```bash
   zip -r practice-quiz-builder.zip practice-quiz-builder
   ```
2. In Claude, upload the zip from your skills list (see [Use skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude)). Code execution must be turned on.
3. Ask for a quiz, for example:
   - "Use practice-quiz-builder to make a 40-question quiz on chapters 5–7 of AP Chemistry."
   - Attach an old test and ask: "Make a new practice quiz covering the same concepts with different questions."

## How Claude uses it

1. Works out the topics and question count from your input, matching the proportions of any sample questions you provide.
2. Writes new questions (never copies of the samples) as JSON. Each wrong choice comes from a realistic mistake, like a dropped ½ or a sin/cos swap.
3. Checks every numeric answer with code.
4. Runs `build_quiz.py` to produce the page and delivers it as an artifact.

## Building a quiz by hand

Requires Python 3.8+ and no extra packages.

```bash
python3 practice-quiz-builder/scripts/build_quiz.py questions.json quiz.html \
  --title "Unit 4 practice quiz" \
  --subtitle "40 questions, 1 point each." \
  --key unit4-quiz
```

| Option | Meaning |
| --- | --- |
| `--title` | Page heading and browser title (required) |
| `--subtitle` | Line under the title, e.g., shared constants like "Use g = 10 m/s²" |
| `--key` | Local-storage key for saved progress; keep it the same when rebuilding a quiz |
| `--seed` | Random seed for shuffling choices (default 7) |

The script rejects malformed questions and prints how the correct answers are spread across A–E.

## Question format

`questions.json` is a list of questions in display order:

```json
{
  "sec": "Projectile motion",
  "text": "A ball rolls horizontally off a 20 m high cliff at 15 m/s. How long is it in the air?",
  "sort": true,
  "opts": [
    ["2.0 s", "Vertical motion is free fall from rest: t = √(2h/g) = √(40/10) = 2.0 s."],
    ["1.3 s", "20/15 mixes the height with the horizontal speed."],
    ["4.0 s", "2h/g = 4 is t², not t."],
    ["1.4 s", "√(h/g) forgets the factor of 2."],
    ["3.0 s", "No combination of the given values produces 3 s."]
  ]
}
```

| Field | Required | Notes |
| --- | --- | --- |
| `sec` | yes | Topic label, used above the question and in the per-topic panel |
| `text` | yes | Plain text; use Unicode for math (², √, θ, ×) |
| `opts` | yes | 2–5 `[choice, explanation]` pairs, **correct choice first** (the script shuffles them) |
| `sort` | no | `true` keeps numeric choices in numeric order |
| `fig` | no | A line graph, described below |

The script places the correct answer so that each letter is used about equally. Avoid "Both A and B" or "None of the above", since choices get reordered.

### Graphs

```json
"fig": {
  "title": "Graph 1: velocity vs. time",
  "xl": "t (s)", "yl": "v (m/s)",
  "xmax": 8, "ymin": 0, "ymax": 10,
  "xs": 1, "ys": 2,
  "pts": [[0, 0], [2, 8], [6, 8], [8, 0]]
}
```

`xs` and `ys` are the gridline steps, and `pts` are the corners of a piecewise-linear graph. Repeat the same `fig` on each question that refers to it.
