# Lesson data for the Madinah Verbs app

You are writing the data for ONE lesson of a Duolingo-style app that follows Dr V. Abdur Rahim's
*Madinah Arabic Reader, Book 2* (Goodword edition, Lessons 1 to 13; these are lessons 11 to 23 of the classic three-book course). The learner has finished Reader Book 1 (Lessons 1 to 10). The learner speaks Bangla and English.
Each lesson in the app has: an optional word list, a short ORIGINAL story that uses those words,
three comprehension questions, and fill-the-gap sentences for practice.

## Inputs (all under /home/user/b2/ unless a full path is given)

- `book/lessonNN/page-XX.png`: scanned pages of the lesson in the Reader. READ ALL PAGES OF YOUR LESSON
  with the Read tool before writing anything. They are the authority for which words and which grammar
  belong to the lesson, and for spelling and vowel marks. The first or last page of a folder may show the
  end of the previous lesson or the start of the next one: go by the lesson headings (الدَّرْسُ ...).
  Pages of earlier Book 2 lessons are in the same tree, and Book 1 pages are in /home/user/b1/book/, if
  you need to check what was taught before.
- `vocab/lessonNN.txt`: English glosses from a published vocabulary list for each lesson (the Arabic
  column could not be extracted). Use it as a checklist of the lesson's new words, and the files of
  earlier lessons (and `vocab_book1/lessonNN.txt` for Book 1) as the list of words the learner already
  knows. If the book pages and this list disagree, the book wins.
- `BOOK1_WORDS.md`: every word the app already teaches in Book 1, with its key, Arabic and lesson.
  A word in that list is NOT new in Book 2. When your story reuses one, copy its key and Arabic into `known`.
- `PRIOR.md`: what each lesson of Books 1 and 2 teaches.
- `example_book1_lesson10.json`: a finished lesson of Book 1. Follow its structure and tone exactly
  (note the two differences for Book 2 below: `known` entries carry `b`, and plural entries may carry `sg`).
- `validate.py`: run `python3 -I /home/user/b2/validate.py /home/user/b2/out/lessonNN.json` and fix
  every ERROR until it prints `RESULT: PASS`.

## Output

Write exactly one file: `/home/user/b2/out/lessonNN.json` (UTF-8 JSON, 1-space indent,
non-ASCII characters written as themselves, not as \u escapes). Do not create or change any other file.

```
{
 "book": 2, "lesson": N,
 "title": {"en": "...", "bn": "..."},          short name of the lesson's theme, en at most 34 characters
 "focus": {"en": "...", "bn": "..."},          2 to 3 sentences: what grammar this lesson teaches, with 1 or 2 tiny vocalised examples
 "words": { key: {"ar","bn","en","t", ...} },  every NEW word of this lesson
 "known": { key: {"ar","bn","en","b","l"} },   earlier words that the story reuses; b = book (1 or 2), l = lesson where first taught
 "story": {"title": {"ar","bn","en"}, "lines": [ {"ar": "surface|key surface|key ...", "bn": "...", "en": "..."} ]},
 "quiz":  [ {"q","bn","en","o":[correct, wrong, wrong, wrong]} x 3 ],
 "gaps":  [ {"w": key, "a": "text before the blank", "b": "text after", "o":[correct, wrong, wrong, wrong], "bn","en"} x 8 to 14 ]
}
```

### words

- Keys: short lowercase ASCII transliterations (`kitab`, `fi`, `hadhihi`), unique in the file.
- `ar`: dictionary form, FULLY vocalised, as the book prints it. Indefinite nouns and adjectives carry
  tanwin (كِتَابٌ, جَدِيدٌ). Diptotes carry a single dammah (آمِنَةُ, زَيْنَبُ). Words the book always uses
  with ال keep it (الْيَابَانُ).
- `t`: `n` noun, `a` adjective, `v` verb, `p` particle (prepositions, question words, conjunctions, يَا, etc.),
  `r` pronoun or demonstrative (هُوَ, هَذَا, ذَلِكَ, attached pronouns), `c` country or place name, `m` personal name,
  `u` number, `x` fixed phrase or expression.
- Nouns (`t":"n"`) need `"g"`: `"m"` or `"f"` (grammatical gender).
- `pl`: the plural of a NEW noun or adjective, when the book gives it in this lesson (one entry, not two).
- A plural (or dual) of a word the learner ALREADY knows from an earlier lesson is its own entry: `ar` =
  the plural form (طُلَّابٌ), `"sg"` = the singular (طَالِبٌ), meaning "students", `g` as for the singular.
- Verbs: every verb form the lesson teaches as something new is an entry (ذَهَبَتْ "she went", ذَهَبُوا
  "they went", أُحِبُّ "I love"). Give `"verb"`: the 3rd person masculine singular PAST of that verb, fully
  vocalised (e.g. "ذَهَبَ", "أَحَبَّ"); the app uses it to show all forms of the verb. Gloss the entry in
  the exact form taught.
- Optional `note_en` / `note_bn`: one short helpful remark (e.g. "sun letter: the ل is not pronounced").
- `bn`: natural Bangladeshi Bangla meaning. `en`: short English meaning.
- Include a word in `words` only if it is NEW in this lesson. A word taught in an earlier lesson (of
  Book 1 or Book 2) goes in `known`, and only if your story uses it.
- Long lessons: include ALL the new words even when there are many (some lessons have 60 or more).
- Include all the personal names the lesson introduces (type `m`).
- If the lesson teaches a grammatical element as vocabulary (e.g. ال, هَذِهِ, attached pronoun ـكَ), include it.

### story

- ORIGINAL text written by you. Do not copy the book's dialogues or exercise sentences. A small plot,
  a little humour or a twist at the end is welcome; it must not be a list of unrelated sentences.
- 14 to 22 lines. Each line is 1 to 3 short sentences (at most 22 words per line).
- Use ONLY vocabulary from this lesson and earlier lessons, and ONLY grammar taught up to and including
  this lesson. No verb forms, pronouns, plurals, duals, tenses, or constructions the learner has not met.
  When unsure whether something has been taught, look at the earlier lessons' pages or leave it out.
- Use every new non-name word at least once (the validator checks; lists longer than 28 words need
  half of them, at least 28 and never more than 45; prefer the most useful words).
  Use several of the names.
- FULL, CORRECT tashkil on every word, including case endings (i'rab) exactly as the grammar requires:
  genitive after prepositions and in idafah, no tanwin on a mudaf or on a noun with ال, diptotes without
  tanwin and with fathah in the genitive, مِنَ before ال, sukun/shaddah on sun and moon letters
  (الشَّمْسُ, الْقَمَرُ), hamzat al-wasl written without hamza (اسْمٌ, ابْنٌ). Write ال at the start of a
  sentence as plain ال (الْكِتَابُ), لَا with its fathah, and proper hamza seats.
- Islamic manners where natural (e.g. no music, alcohol, dating). Keep it wholesome and simple.
- Token notation in `ar`: every word is `surface|key`, separated by single spaces. `surface` is the word
  exactly as it appears in the sentence, with any punctuation attached to it (`السَّمَاءِ.|sama`,
  `«أَيْنَ|ayna`, `السَّاعَةُ؟»|saa`, `مُحَمَّدٌ:|muhammad`). `key` is its entry in `words` or `known`.
  A written word made of two entries joins the keys with `+` (`وَالْقَلَمُ|wa+qalam`, `أَهِيَ|a+hiya`,
  `كِتَابُهُ|kitab+hu`). Punctuation allowed: `. ، ؟ ! : « »`. Speaker labels are tokens too.
- `bn` and `en`: faithful, natural translations of the whole line. Quote marks: `«…»` in Bangla, `“…”` in English.

### quiz

Three comprehension questions about your story, in Arabic the learner can read (fully vocalised),
with `bn` and `en` translations of the question. `o` has four short Arabic answers; THE FIRST IS THE
CORRECT ONE (the app shuffles them). Wrong answers must be clearly wrong according to the story.

### gaps

12 to 14 fill-the-gap sentences for practice, each testing one NEW word (`w` = its key, not a name),
covering at least 8 different words (or all of them if the lesson has fewer) and a mix of word types.
Keep each completed sentence to at most 8 words: the app also uses these sentences for a
"build the sentence from word tiles" exercise and a "what does this sentence mean" exercise, so each
must be a complete, natural sentence (or a short question and answer) with one clearly right word order. The sentence is `a` + blank + `b`
(either may be empty). `o`: four options in the exact surface form that fits the blank; THE FIRST IS
CORRECT. Every wrong option must make the sentence clearly ungrammatical or nonsensical for a beginner;
never offer a wrong option that could also be right. `bn`/`en` translate the completed sentence.
Sentences use only known vocabulary and grammar, fully vocalised.

## Quality bar

The person who uses this app will study from it, and a teacher will read it. A wrong vowel mark or a
wrong case ending is a real defect. After the validator passes, re-read every Arabic word of the story,
quiz and gaps once more, slowly, checking tashkil and i'rab, then check each Bangla line reads naturally.

## Your final message

Reply with: the validator's last output line, the count of words, and a short list of anything you
were unsure about (words whose lesson you could not confirm, grammar you avoided, places where the
vocabulary list and the book disagreed). Do not paste the JSON.
