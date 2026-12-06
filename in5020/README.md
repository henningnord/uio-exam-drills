# IN5020 exam drill

A calm, one-question-at-a-time practice tool for the written exam in **IN5020 Distributed Systems** (University of Oslo, autumn 2026). It has 224 multiple-choice questions in the same format as the exam: about four options and exactly one correct answer. Every question comes with an explanation of why the right answer is right and why the others are wrong.

**Practise now:** https://henningnord.github.io/uio-exam-drills/in5020/

- **Start practising** gives you a short round from the whole course. Questions you miss come back later in the round, along with another question from the same lecture, and weak lectures come up more often in later rounds.
- **Study a lecture** opens a short study guide for each of L01–L12: a summary, the key concepts with simple Excalidraw diagrams, step-by-step animations of how the mechanisms work (RPC, vector clocks, snapshots, replication, Paxos, two-phase commit, Pastry routing and more), and what to remember for the exam. Each guide ends with practice questions for that lecture.
- **Mock exam** follows the real format: 20, 30 or 40 questions spread over all lectures, a 4-hour clock, and no feedback until you hand in. You then get a per-lecture score and every explanation.
- **Full exams** are complete 30-question practice papers in Norwegian, laid out like the real written exam: 3 or 4 points per question (100 in total), 4 hours, answers only after you hand in, and a grade on the 2025 scale. The calculation and algorithm questions (vector clocks, Ricart–Agrawala, Chandy–Lamport, Paxos, 2PC, byte order, token and leaky buckets, quorums, Pastry and more) use new numbers in every exam. Once you have submitted an exam, its questions also turn up in practice.
- **All questions** lets you browse the whole bank and filter by lecture, question type (sample exam, reworked sample, new), source or your own status.

Your progress is saved in your browser (`localStorage`). Nothing is sent anywhere.

## Run it locally

You only need a browser. `index.html` is self-contained (questions, diagrams and font are inlined), so it also works offline.

```bash
git clone https://github.com/henningnord/uio-exam-drills.git
```

```bash
open uio-exam-drills/in5020/index.html
```

(On Linux use `xdg-open`, on Windows `start`, or double-click the file.)

To rebuild after changing questions, diagrams or the page, use Python 3.9 or newer. There are no other dependencies. Run it from the `in5020/` folder.

```bash
python3 scripts/build.py
```

## Project layout

| Path | What it is |
|---|---|
| `index.html` | The built app. Generated, so don't edit it by hand. |
| `src/template.html` | The page: markup, styles and logic. |
| `data/questions.json` | The question bank, one question per line. |
| `guides/*.py` | One study guide per lecture: its text plus the Excalidraw scenes, written in Python. |
| `data/guides.json` | The guide text, generated from `guides/*.py`. |
| `diagrams/*.excalidraw`, `diagrams/guides/*.excalidraw` | Editable Excalidraw scenes (lecture overviews and guide diagrams). |
| `diagrams/**/*.svg` | The same scenes exported by Excalidraw. These are what the app shows. |
| `fonts/` | Virgil, Excalidraw's hand-drawn font, with its licence. |
| `scripts/build.py` | Validates the bank and builds `index.html`. |
| `scripts/guides.py` | Checks the guide layouts and writes the guide scenes and text. |
| `scripts/render_server.py`, `scripts/render.html` | Render every `.excalidraw` scene to SVG with Excalidraw's own exporter. |

## Contributing

Corrections are the most valuable contribution. If an answer key looks wrong or a question is ambiguous, open an issue with the question id (shown under every explanation), what you think is wrong, and the slide or textbook section that settles it.

### Add or fix a question

Each line in `data/questions.json` is one question:

```json
{"id": "time-24", "topic": "time-coordination", "origin": "new", "source": "lecture", "ref": "L05 p.31",
 "question": "…", "options": ["…", "…", "…", "…"], "answer": 2, "shuffle": true,
 "explanation": "Why the answer is right, and why the tempting wrong options are wrong."}
```

- `topic` is one of `intro`, `system-models`, `object-based`, `components-web`, `time-coordination`, `replication`, `mobile-ubicomp`, `comm-paradigms`, `p2p`, `paxos-transactions`, `multimedia`, `web-cloud-iot` or `assignments`.
- `origin` is `original` (a question from the official sample exam, with `sampleNo`), `reworked` (the same concept tested a new way, with `basedOn`) or `new`.
- `source` is `lecture`, `group` (group session), `textbook` or `assignment`. `ref` says where to check the answer.
- `answer` is the index of the single correct option. Use exactly four options, or exactly `["True", "False"]`.
- Set `"shuffle": false` if an option refers to other options ("All of the above", "Both b and c").
- For anything you compute (vector clocks, consistent cuts, quorums, Paxos traces, byte order), check the answer with a small script before you submit it.

Then validate and rebuild:

```bash
python3 scripts/build.py --check
```

```bash
python3 scripts/build.py
```

Commit both `data/questions.json` and the regenerated `index.html`, and open a pull request.

### Improve a study guide

Each lecture's guide is one file in `guides/` (see `guides/L03_object-based.py` for a complete example). It holds the text (`GUIDE`) and the diagrams (`scenes()`), drawn with the small helper in `scripts/excal.py`. Every shape takes a `step`: `0` is always shown, and `1`, `2`, … appear one at a time when the reader clicks *Next step*, with one caption per step.

1. Edit the guide file.
2. Check the layout (overlapping labels, text outside the canvas, missing captions):

```bash
python3 scripts/guides.py --check
```

3. Write the scenes and the guide text:

```bash
python3 scripts/guides.py
```

4. Render the SVGs with Excalidraw. Start the render server, then open http://127.0.0.1:8768/scripts/render.html and wait for "scenes rendered":

```bash
python3 scripts/render_server.py
```

5. Build:

```bash
python3 scripts/build.py
```

You can also open any `.excalidraw` file at [excalidraw.com](https://excalidraw.com) to look at it or sketch a change, but keep `guides/*.py` as the source so the steps stay in order.

### Write or fix a full exam

Each practice exam is one file in `exams/` (for example `exams/practice_1.py`). It holds the questions (`EXAM`), the figures drawn with `scripts/excal.py` (`scenes()`), and `computed()`, which recalculates the answer to every calculation question from the same data the figure is drawn from. The validator refuses an exam whose key disagrees with that calculation, and it also checks the format: 30 questions, 20 × 3 + 10 × 4 = 100 points, four options each, every lecture covered and correct answers spread over the four positions.

```bash
python3 scripts/exams.py --check
```

```bash
python3 scripts/exams.py
```

Then render the figures as for the study guides (`python3 scripts/render_server.py`, open the render page) and run `python3 scripts/build.py`.

### Change the app

Edit `src/template.html`, rebuild, and open `index.html` to check it. Keep it calm: one obvious next step on every screen, nothing timed during practice, and both light and dark mode.

## Content and licences

- Code: MIT (see `LICENSE`).
- This is a student-made study aid and is not affiliated with or endorsed by the University of Oslo. Questions marked "Sample exam" reproduce the course's published sample exam questions for study purposes, and their copyright stays with their authors. All other questions were written for this project from the course's public schedule and reading list. No lecture slides or course files are included.
- The Virgil font is © Excalidraw and licensed under the SIL Open Font License 1.1 (`fonts/OFL.txt`). The diagrams were made with [Excalidraw](https://github.com/excalidraw/excalidraw).
