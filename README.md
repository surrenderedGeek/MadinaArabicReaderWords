# Madinah Arabic Reader Words

A Duolingo-style web app for learning the words of the *Madinah Arabic Reader* (Goodword edition, Readers 1 to 8) in Bangla and English. It is one static page (`index.html`) plus data files, with no server needed.

**What it has**
- Every lesson of Readers 1 to 8 (72 lessons, 2,379 words): an optional word list, an AI-written story that uses the words, three comprehension questions, then a path of short practice lessons and a unit review.
- Verb cards with all forms (past, present, command, masdar) and pictures, taken from the Arabic Verb Lab verb data.
- Number builder: endless, code-generated drills for the number rules (gender reversal, 11 to 19, tens, hundreds), unlocked as you reach the lessons that teach them.
- My words: every word with a memory-strength bar, searchable and filterable by book.
- Hearts, XP, daily goal and streak. Progress is saved in the browser (`madinah-verbs-v1`).

**Note:** the stories, translations and practice sentences were written and checked by AI only. They have not been reviewed by a teacher.

## Layout

| Path | What it is |
|---|---|
| `index.html`, `data/b1.js` to `data/b8.js`, `verb-images/` | The built app. Open `index.html` through any static server. |
| `src.html` | App source (HTML, CSS and JS in one file). `build.py` fills it with data. |
| `lessons/b1` to `lessons/b8` | One JSON file per lesson: words, known words, story, quiz and gap sentences. |
| `data.js` | The five-verb starter unit. |
| `source/madinah-verbs.json` | Verb database (785 Madinah verbs) used for verb cards. |
| `build.py` | Builds `data/bN.js` and `index.html` (see below). |
| `pipeline/` | How the lessons were made: specs, reviewer rules, validators and helper scripts for Book 1 (`b1`), Book 2 (`b2`) and Books 3 to 8 (`b3plus`). |
| `tests/` | Playwright scripts: `t8.js <book>` walks every screen of a book, `tnum.js` tests the Number builder and My words. |

## Build

```
python3 -I build.py lessons/b8 8 source/madinah-verbs.json verb-images/
```

Run it once per book (`lessons/bN N`). Each run writes `data/bN.js` and regenerates `index.html`, which loads every `data/b*.js` present.

Serve locally with `python3 -m http.server 8765` and open `http://localhost:8765/index.html`.

## Lesson file format

See `pipeline/b3plus/SPEC.md`. Do not rename word keys: progress is stored per word id (`w<book>_<lesson>-<key>`, Book 1: `w<lesson>-<key>`).

## Pipeline notes

The scripts in `pipeline/b3plus` expect this working layout (they were run in a scratch folder): `/home/user/pipe` for the scripts, `/home/user/bN/book/lessonNN/page-XX.png` for scanned pages, `/home/user/bN/out/` for lesson files, and `/home/user/app/lessons/` for the finished books. Change the paths at the top of each script to reuse them. The scanned book pages are not included.

Typical order for a new lesson set: `prep.py` (render pages), scout notes (`SCOUT.md`), `mkprior.py`, writers following `SPEC.md`, `reconcile.py B` (remove words an earlier lesson already teaches), review following `REVIEW.md`, `reconcile.py B --final`, `build.py`, `tests/t8.js B`.
