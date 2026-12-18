#!/usr/bin/env python3
"""Build a single-file practice quiz page from a questions JSON file.

Usage:
  python3 build_quiz.py questions.json out.html --title "Unit 3 practice quiz" \
      --subtitle "40 questions, 1 point each." [--key unit3-quiz] [--seed 7]

questions.json is a list of objects, in the order they should appear:
  {
    "sec":  "Section / topic label",            # required, used for the By-topic panel
    "text": "Question stem (plain text)",        # required
    "opts": [["correct choice", "why it is right"],
             ["wrong choice", "the specific mistake that leads here"], ...],
                                                 # 2-5 choices, CORRECT ONE FIRST
    "sort": true,                                # optional: numeric choices, keep in numeric order
    "fig":  {...}                                # optional line graph, see below
  }

fig (piecewise-linear graph drawn as SVG):
  {"title": "Graph 1: velocity vs. time", "xl": "t (s)", "yl": "v (m/s)",
   "xmax": 8, "ymin": 0, "ymax": 10, "xs": 1, "ys": 2,
   "pts": [[0,0],[2,8],[6,8],[8,0]]}
"""
import argparse, json, random, re, sys, html
from pathlib import Path

SUP = str.maketrans('⁻⁰¹²³⁴⁵⁶⁷⁸⁹', '-0123456789')

def num(s):
    t = s.replace('−', '-')
    m = re.match(r'[-+]?\d*\.?\d+', t)
    if not m:
        return None
    v = float(m.group())
    e = re.search(r'× ?10([⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+)', t)
    if e:
        v *= 10 ** int(e.group(1).translate(SUP))
    return v

def validate(qs):
    errs = []
    for i, q in enumerate(qs, 1):
        for k in ('sec', 'text', 'opts'):
            if not q.get(k):
                errs.append(f'Q{i}: missing {k}')
        o = q.get('opts') or []
        if not 2 <= len(o) <= 5:
            errs.append(f'Q{i}: needs 2-5 options, has {len(o)}')
        for j, pair in enumerate(o):
            if not (isinstance(pair, list) and len(pair) == 2 and all(isinstance(x, str) and x.strip() for x in pair)):
                errs.append(f'Q{i} option {j+1}: must be ["choice text", "explanation"]')
        texts = [p[0].strip().lower() for p in o if isinstance(p, list) and p]
        if len(set(texts)) != len(texts):
            errs.append(f'Q{i}: duplicate choice text')
        f = q.get('fig')
        if f:
            for k in ('title', 'xl', 'yl', 'xmax', 'ymin', 'ymax', 'xs', 'ys', 'pts'):
                if k not in f:
                    errs.append(f'Q{i}: fig missing {k}')
    return errs

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('questions'); ap.add_argument('out')
    ap.add_argument('--title', required=True)
    ap.add_argument('--subtitle', default='')
    ap.add_argument('--key', default=None, help='localStorage key; keep it stable across rebuilds')
    ap.add_argument('--seed', type=int, default=7)
    a = ap.parse_args()

    qs = json.loads(Path(a.questions).read_text(encoding='utf-8'))
    errs = validate(qs)
    if errs:
        sys.exit('Invalid questions:\n  ' + '\n  '.join(errs))

    rng = random.Random(a.seed)
    letters = 'ABCDE'
    cnt = {L: 0 for L in letters}
    out = []
    for i, q in enumerate(qs, 1):
        base = [dict(t=t, e=e, c=(j == 0)) for j, (t, e) in enumerate(q['opts'])]
        if q.get('sort') and all(num(o['t']) is not None for o in base):
            asc = sorted(base, key=lambda o: num(o['t']))
            cands = [asc, asc[::-1]]
        else:
            cands = []
            for _ in range(8):
                b = base[:]; rng.shuffle(b); cands.append(b)
        pos = lambda o: [p['c'] for p in o].index(True)
        best = min(cands, key=lambda o: (cnt[letters[pos(o)]], rng.random()))
        cnt[letters[pos(best)]] += 1
        out.append(dict(n=i, sec=q['sec'], text=q['text'], fig=q.get('fig'), opts=best))

    key = a.key or re.sub(r'[^a-z0-9]+', '-', a.title.lower()).strip('-')
    secs = list(dict.fromkeys(q['sec'] for q in qs))
    search = (f"A {len(qs)}-question multiple-choice practice quiz covering {', '.join(secs[:6])}. "
              "Answer with lettered buttons, get instant feedback with an explanation for every choice, "
              "redo any question, and track a score and per-topic results, like an online practice test.")
    tpl = (Path(__file__).resolve().parent.parent / 'assets' / 'template.html').read_text(encoding='utf-8')
    data = json.dumps(out, ensure_ascii=False).replace('</', '<\\/')
    page = (tpl.replace('__DATA__', data)
               .replace('__TITLE__', html.escape(a.title))
               .replace('__SUBTITLE__', html.escape(a.subtitle))
               .replace('__KEY__', re.sub(r"[^A-Za-z0-9_-]", '', key))
               .replace('__N__', str(len(qs)))
               .replace('__SEARCH__', html.escape(search[:590], quote=True)))
    Path(a.out).write_text(page, encoding='utf-8')
    print(f'Wrote {a.out}: {len(qs)} questions, answer letters {cnt}')

if __name__ == '__main__':
    main()
