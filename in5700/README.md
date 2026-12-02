# IN5700 flashcards

Flip-card practice for the oral exam in **IN5700 Fog and Cloud Computing** (University of Oslo, autumn 2026). It covers all 192 sample exam questions from the course page plus 31 cards on the group project (the OMNeT++ smart garbage collection simulation). Each card has the question on the front, and on the back an exam-style answer, a plain-language explanation, and the slide it comes from.

**Practise now:** https://henningnord.github.io/uio-exam-drills/in5700/

- **Live room**: everyone uses their own computer. One person creates a room and shares the 5-letter code or invite link; everyone who joins sees the same card, whose turn it is and the scores. The turn rotates through all players. Whoever asks can peek at the answer before it is shown to everyone, and anyone can flip or mark the answer.
- **One screen**: two people share one computer and take turns.
- **Solo**: practise alone. Missed cards are remembered in your browser, so you can retry only those.
- **Browse all cards**: search and read every question and answer by topic.

About 30 diagrams are drawn with Excalidraw. The ones that show a process (message sequences, session guarantees, data staging, ECMP collisions, Docker pull/run/build and more) play step by step.

Answers follow the lecturer's slides. Where the slides don't cover something, the source line on the card is orange and says so.

## How live rooms work

GitHub Pages only serves static files, and two browsers can't find each other without a server in the middle, so live rooms use a small [Convex](https://www.convex.dev) backend (`convex/`). Each room is one document holding the deck, the current card, whose turn it is and the scores. Every player's page subscribes to it and gets changes instantly. Actions carry the version the player was looking at, so if two people press a button at the same moment only the first counts. Rooms nobody has touched for three days are deleted when a new room is created.

Solo, one-screen mode and Browse work without the backend.

## Run it locally

Commands below run from the `in5700/` folder.

```bash
python3 tools/server.py 8765
```

Then open http://localhost:8765/. (The page loads `cards.json` and `diagrams.json`, so it needs a web server rather than a double-clicked file.)

## Rebuild

```bash
python3 build.py
```

This checks the card counts per sheet and writes `index.html`, `cards.json` and `diagrams.json`. To change a diagram, edit `diagrams.js`, open http://localhost:8765/tools/render.html (it renders every scene with Excalidraw's own exporter and saves `build/diagrams.json`), then run the build.

To change the backend:

```bash
npm install
```

```bash
npx convex deploy
```

## Project layout

| Path | What it is |
|---|---|
| `index.html`, `cards.json`, `diagrams.json` | The built site. Generated; don't edit by hand. |
| `app.html` | The page: markup, styles and logic. |
| `content/*.json` | Questions and answers, one file per question sheet. |
| `content/project.py` | The group-project cards; writes `content/project.json`. |
| `diagrams.js` | Excalidraw scenes and their animation steps. |
| `tools/render.html`, `tools/server.py` | Render the scenes to SVG with Excalidraw; local server. |
| `convex/` | Live-room backend (schema and functions). |
| `assets/Virgil.woff2` | Virgil, Excalidraw's hand-drawn font (SIL Open Font License 1.1). |

## Corrections

If an answer looks wrong, open an issue with the topic and question number and the slide that settles it.
