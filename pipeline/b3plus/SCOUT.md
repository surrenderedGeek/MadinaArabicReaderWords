# Scout notes for one lesson

You are preparing short reference notes for the writers of an Arabic-learning app that follows the
*Madinah Arabic Reader* (Goodword edition, by Dr V. Abdur Rahim). You are given ONE lesson: Book B,
Lesson N. Its scanned pages are in `/home/user/bB/book/lessonNN/` (PNG files, in filename order).

1. Read ALL the page images of that folder with the Read tool, in order. The first page or the last
   page of the folder may show the end of the previous lesson or the start of the next one: cover only
   what lies between this lesson's heading (الدَّرْسُ ... / LESSON N) and the next lesson's heading.
2. Write exactly one file, `/home/user/bB/scout/lessonNN.md`, with exactly these sections:

```
# Book B Lesson N
## Topic
One or two lines: what the main text is (for example "dialogue between a teacher and students about ...")
and what the lesson is about.
## Grammar taught
At most 12 bullets. Each bullet is ONE specific point this lesson teaches as new, with a short fully
vocalised example taken from the lesson. Be concrete: list the actual verb forms shown (tense, persons,
mood: يَذْهَبُ، تَذْهَبُ، أَذْهَبُ ...), each new particle and what it does to the word after it, new sentence
patterns, number rules, patterns of derived verbs, and so on. Go by the book's own grammar notes
(the English explanations and tables) and by what its exercises drill.
## Used without explanation
At most 5 bullets: forms or constructions that the texts use as if already known (or "none").
## New words
One entry per line, nothing else on the line:
ARABIC = English meaning
- Arabic exactly as printed, fully vocalised.
- Verbs: `past، present (masdar) = to ...` when the book gives these parts, else the form printed.
- Nouns and adjectives: add the plural when the book gives it: `كِتَابٌ (ج كُتُبٌ) = book`.
- First the entries of the lesson's own new-words / vocabulary list if it has one (write the line
  `(from the lesson's vocabulary list)` above them), then under the line `(from the texts)` other words
  of the main text and examples that look new at this level. Personal names go on one last line:
  `Names: خَالِدٌ، زَيْنَبُ`.
```

Rules: copy the Arabic with its vowel marks as printed; if a mark cannot be read, put (?) after the
word, do not guess. Keep the file under about 130 lines. No commentary outside these sections. Do not
create or change any other file.

Final message: one line with the number of grammar bullets and of words, whether the lesson has its
own vocabulary list, and whether the first or last page belonged to another lesson.
