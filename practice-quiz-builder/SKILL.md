---
name: practice-quiz-builder
description: Build an interactive multiple-choice practice quiz page (Practice Quiz 2 format) with per-choice explanations, from sample questions, a practice test, or a description of the units or topics to cover.
---

# Practice quiz builder

Turns either (a) sample questions / an old practice test, or (b) a prompt naming the units, topics or learning goals, into a single-page interactive quiz:

- one question at a time, lettered answer buttons (A–E), instant right/wrong feedback
- after answering, **every** choice shows an explanation: the correct one gets the worked reasoning, each wrong one names the specific mistake that produces it
- "Redo this question" for misclicks, a flag icon by the question number (F key) with a "Show only flagged" filter, numbered question grid (green/red, orange dot when flagged), "Next unanswered", "Show only missed", "Retry missed", "Start over"
- score and a "By topic" breakdown, keyboard shortcuts, progress saved in the browser
- optional line graphs (position/velocity-time style) drawn as SVG from data

Files:
- `assets/template.html` — the page (do not hand-edit per quiz; the build script fills it)
- `scripts/build_quiz.py` — validates the questions, places correct answers evenly across letters, fills the template

## Workflow

1. **Settle the scope.** From the input, list the topics/units and decide the question count (default: whatever the user asks; otherwise ~1.5–3 questions per subtopic, 20–100 total). If sample questions were given, cover the same concepts in roughly the same proportions, but write **new, distinct** questions: different numbers, objects and situations, never copies or light rewordings. Read attached files first (docx → pandoc, PDF → pdftotext) to get their topics, difficulty and conventions (units, constants such as g = 9.8 vs 10 m/s², notation).

2. **Write the questions as JSON** (`questions.json`), in teaching order, grouped by a `sec` label (the topic shown above the question and in the By-topic panel). Format of each item:

```json
{"sec": "Projectile motion",
 "text": "A ball rolls horizontally off a 20 m high cliff at 15 m/s. How long is it in the air?",
 "sort": true,
 "opts": [["2.0 s", "Vertical motion is free fall from rest: t = √(2h/g) = √(40/10) = 2.0 s."],
          ["1.3 s", "20/15 mixes the height with the horizontal speed; horizontal speed does not set the fall time."],
          ["4.0 s", "2h/g = 4 is t², not t."],
          ["1.4 s", "√(h/g) forgets the factor of 2."],
          ["3.0 s", "No combination of the given values produces 3 s."]]}
```

Rules:
- **Correct choice first** in `opts`; the script shuffles and balances letters. Give 4–5 choices (2–5 allowed).
- `"sort": true` for numeric choices so they display in numeric order.
- Distractors must come from real mistakes (dropped ½, wrong component, sin↔cos, adding perpendicular vectors, confusing distance with displacement, inverting a ratio). Each wrong-choice explanation names that mistake in one sentence. Never use "Both A and B", "None of the above" or letter references, since choices are reordered.
- Plain-text math with Unicode (², √, θ, ×, ⁻¹¹, ½); no LaTeX, no HTML.
- State shared constants once in the subtitle (e.g., "Use g = 10 m/s² throughout.").
- A question may reference "the previous question"; keep those pairs adjacent and in order.
- Graph questions: add a `fig` object `{"title","xl","yl","xmax","ymin","ymax","xs","ys","pts":[[x,y],...]}` (piecewise-linear; xs/ys are gridline steps). Repeat the same `fig` on each question that uses it.

3. **Check every answer.** Compute each numeric answer and distractor with Python rather than by hand, and confirm each explanation's arithmetic matches its choice. Make sure exactly one choice is correct and the stem gives all needed values. For a long quiz, have a separate agent (if available) re-solve a sample of questions blind and compare.

4. **Build:**
```bash
python3 scripts/build_quiz.py questions.json quiz.html --title "Unit 4 practice quiz" --subtitle "40 questions, 1 point each." --key unit4-quiz
```
Keep `--key` the same when rebuilding a quiz so saved progress carries over. The script refuses malformed questions and prints the answer-letter balance.

5. **Look at it once** in a headless browser if available (answer one question, confirm explanations show and there are no console errors), then deliver it as an artifact (a self-contained HTML page) or, if artifacts are unavailable, send the HTML file.

## Revisions
To change questions, edit `questions.json` and rebuild with the same `--key`, then update the existing artifact rather than making a new one.
