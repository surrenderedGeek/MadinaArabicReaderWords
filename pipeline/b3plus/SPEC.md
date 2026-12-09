# Lesson data for the Madinah Verbs app (Reader Books 3 to 8)

You are writing the data for ONE lesson of a Duolingo-style app that follows Dr V. Abdur Rahim's
*Madinah Arabic Reader* (Goodword edition, eight books). Your prompt names the book B and the lesson N.
Reader Books 3, 4 and 5 are the classic "Book Two" of the Madinah course (its lessons 1 to 31); Reader
Books 6, 7 and 8 come from the classic "Book Three". Lesson numbers in the app are the Reader's own
(each Reader starts again at Lesson 1). The learner has finished every earlier Reader and every earlier
lesson of this Reader. The learner speaks Bangla and English.
Each lesson in the app has: an optional word list, a short ORIGINAL story that uses those words,
three comprehension questions, and fill-the-gap sentences for practice.

## Inputs

- `/home/user/bB/book/lessonNN/page-XX.png`: scanned pages of your lesson. READ ALL PAGES OF YOUR LESSON
  with the Read tool, in order, before writing anything. They are the authority for which words and
  which grammar belong to the lesson, and for spelling and vowel marks. The first or last page of a
  folder may show the end of the previous lesson or the start of the next one: go by the lesson
  headings (الدَّرْسُ ... / LESSON N).
- `/home/user/bB/scout/lessonNN.md`: a helper's quick notes on your lesson (topic, grammar taught, a
  rough word list). A starting point only; it can contain misreadings. The pages win.
- `/home/user/bB/scout/lessonMM.md` for every EARLIER lesson of this Reader (MM < NN): read them all.
  They tell you what the learner already knows from this book (grammar and words).
- `/home/user/bB/PRIOR.md`: what every lesson of the earlier Readers teaches (grammar), in order.
- `/home/user/pipe/words/b1.md`, `b2.md`, ...: every word the app already teaches in the finished
  Readers, with key, Arabic and lesson. Read the lists of Books 1 and 2 and of the Reader just before
  yours in full; use the lookup tool for the rest.
- Lookup tool: `python3 -I /home/user/pipe/find.py كتاب ذهب مدرسة` (any number of words, vowel marks
  optional). For each word it prints where the app first teaches it (book, lesson, key, meaning), and,
  for verbs, the app's verb database entry (past, present, masdar, command, meanings). Use it for
  every word you are not sure about, and for every verb.
- `/home/user/bB/vocab/lessonNN.txt` (Books 3 to 5 only, may be missing): English glosses from a
  published vocabulary list for the lesson. A checklist only; it is noisy and the pages win.
- `/home/user/app/lessons/b2/lesson13.json`: a finished lesson. Follow its structure and tone (the
  verb rules below are new).
- Validator: `python3 -I /home/user/pipe/validate.py /home/user/bB/out/lessonNN.json`. Fix every
  ERROR until it prints `RESULT: PASS`, and resolve every WARN that mentions the index (a word you
  call new that is already taught, or a "known" word the index does not have).

## Output

Write exactly one file: `/home/user/bB/out/lessonNN.json` (UTF-8 JSON, 1-space indent, non-ASCII
characters written as themselves, not as \u escapes). Do not create or change any other file.

```
{
 "book": B, "lesson": N,
 "title": {"en": "...", "bn": "..."},          short name of the lesson's theme or grammar point, en at most 34 characters
 "focus": {"en": "...", "bn": "..."},          2 to 4 sentences: what grammar this lesson teaches, with 1 to 3 tiny vocalised examples
 "words": { key: {"ar","bn","en","t", ...} },  every NEW word of this lesson
 "known": { key: {"ar","bn","en","b","l"} },   earlier words that the story reuses; b = book, l = lesson where first taught
 "story": {"title": {"ar","bn","en"}, "lines": [ {"ar": "surface|key surface|key ...", "bn": "...", "en": "..."} ]},
 "quiz":  [ {"q","bn","en","o":[correct, wrong, wrong, wrong]} x 3 ],
 "gaps":  [ {"w": key, "a": "text before the blank", "b": "text after", "o":[correct, wrong, wrong, wrong], "bn","en"} x 12 to 14 ]
}
```

### words

- Keys: short lowercase ASCII transliterations (`kitab`, `fi`, `kataba`), unique in the file.
- `ar`: dictionary form, FULLY vocalised, as the book prints it. Indefinite nouns and adjectives carry
  tanwin (كِتَابٌ, جَدِيدٌ). Diptotes carry a single dammah (مَسَاجِدُ, زَيْنَبُ). Words the book always uses
  with ال keep it.
- `t`: `n` noun, `a` adjective, `v` verb, `p` particle (prepositions, question words, conjunctions,
  لَمْ، لَنْ، أَنْ ...), `r` pronoun or demonstrative, `c` country or place name, `m` personal name,
  `u` number, `x` fixed phrase or expression.
- Nouns (`"t":"n"`) need `"g"`: `"m"` or `"f"` (grammatical gender).
- `pl`: the plural of a NEW noun or adjective when the book gives it (one entry, not two).
- A plural or dual of a word the learner ALREADY knows is its own entry only when this lesson teaches
  it: `ar` = the plural (طُلَّابٌ), `"sg"` = the singular (طَالِبٌ), `g` as for the singular.
- Optional `note_en` / `note_bn`: one short helpful remark.
- `bn`: natural Bangladeshi Bangla meaning. `en`: short English meaning.
- Include a word in `words` only if it is NEW in this lesson. A word taught earlier goes in `known`,
  and only if your story uses it. Check with find.py and the earlier scout notes.
- Include ALL the new words of the lesson: the lesson's own new-words / vocabulary list first, then
  other words that first appear in its texts, examples and exercises. If that gives more than about 90
  entries (not counting names), keep the 90 most useful (words of the main text and common words
  first; leave out rare place names and one-off words) and say in your final message how many you
  left out.
- Include the personal names the lesson introduces (type `m`).
- If the lesson teaches a grammatical element as vocabulary (a particle, a pronoun, a pattern word,
  a grammar term the book expects the learner to know such as مَرْفُوعٌ), include it.

### Verbs (important from Book 3 on)

- A NEW verb is ONE entry in its dictionary form: `ar` = 3rd person masculine singular PAST, fully
  vocalised (كَتَبَ); `"t":"v"`; `"pres"` = 3rd person masculine singular present (يَكْتُبُ); `"mas"` =
  the masdar when the book gives it or when find.py's verb database gives it (كِتَابَةٌ, with tanwin, no ال);
  `en` "to write", `bn` "লেখা". Run find.py on every verb: if the page and the verb database differ in a
  vowel, look at the page again; the page wins, and you mention it in your final message.
- In the story and the gaps, any conjugated form of a verb is a token with that verb's key
  (`يَكْتُبُونَ|kataba`), as long as the tense, person and mood have been taught by this lesson.
- When the lesson's main point is a new FORM of verbs (for example the first lesson on the present
  tense, on the imperative, on لَمْ with the jussive, on a derived pattern), also add up to 6 "form"
  entries for the book's own model examples: `ar` = the form (يَذْهَبُ), `"verb"` = its 3rd person
  masculine singular past (ذَهَبَ), `"t":"v"`, meaning in that exact form ("he goes"). Do not add form
  entries for every verb.
- A verb the learner knows from an earlier lesson and that your story uses goes in `known`, in the
  form the index lists (usually the 3ms past), whatever conjugated form the story shows.
- Irregular ready-made words the book lists as vocabulary (هَاتِ، تَعَالَ، لَيْسَ) are entries as printed.

### story

- ORIGINAL text written by you. Do not copy the book's dialogues or exercise sentences. A small plot,
  a little humour or a twist at the end is welcome; it must not be a list of unrelated sentences.
- 14 to 24 lines. Each line is 1 to 3 short sentences (at most 22 words per line).
- Use ONLY vocabulary from this lesson and earlier lessons, and ONLY grammar taught up to and including
  this lesson. No verb tenses, persons, moods, derived patterns, particles or constructions the learner
  has not met. When unsure whether something has been taught, check PRIOR.md, the scout notes and
  find.py, or leave it out. Every word that is not new in this lesson needs a `known` entry with the
  right book and lesson, so every such word must really be in the index or in an earlier scout note.
- Use every new non-name word at least once when the list has up to 28 words; longer lists need half
  of the words, at least 28 and never more than 45 (prefer the most useful). The validator checks.
  Use several of the names.
- FULL, CORRECT tashkil on every word, including case endings (i'rab) and verb mood endings exactly as
  the grammar requires: genitive after prepositions and in idafah, no tanwin on a mudaf or with ال,
  diptotes, مِنَ / عَنِ before ال, sun and moon letters (الشَّمْسُ, الْقَمَرُ), hamzat al-wasl written without
  hamza (اسْمٌ, ابْنٌ, اجْلِسْ), accusative objects, subjunctive after أَنْ / لَنْ, jussive after لَمْ / لَا of
  prohibition, the right vowel on the present-tense prefix and stem of each verb.
- Do NOT quote the Qur'an or hadith in the story, quiz or gaps (a misquoted ayah is worse than none),
  even if the lesson does. Everyday phrases such as إِنْ شَاءَ اللهُ، الْحَمْدُ لِلَّهِ، السَّلَامُ عَلَيْكُمْ are fine
  once the learner knows them.
- Islamic manners where natural (no music, alcohol, dating). Keep it wholesome and simple.
- Token notation in `ar`: every word is `surface|key`, separated by single spaces. `surface` is the word
  exactly as it appears in the sentence, with any punctuation attached to it (`السَّمَاءِ.|sama`,
  `«أَيْنَ|ayna`, `مُحَمَّدٌ:|muhammad`). `key` is its entry in `words` or `known`. A written word made of
  two or more entries joins the keys with `+` (`وَالْقَلَمُ|wa+qalam`, `كِتَابُهُ|kitab+hu`,
  `فَكَتَبْتُهُ|fa+kataba+hu`). Punctuation allowed: `. ، ؟ ! : « »`. Speaker labels are tokens too.
- `bn` and `en`: faithful, natural translations of the whole line. Quote marks: `«…»` in Bangla, `“…”` in English.

### quiz

Three comprehension questions about your story, in Arabic the learner can read (fully vocalised),
with `bn` and `en` translations of the question. `o` has four short Arabic answers; THE FIRST IS THE
CORRECT ONE (the app shuffles them). Wrong answers must be clearly wrong according to the story.

### gaps

12 to 14 fill-the-gap sentences for practice, each testing one NEW word (`w` = its key, not a name),
covering at least 8 different words and a mix of word types; when the lesson teaches verb forms, let
several gaps ask for the right form of a new verb. Keep each completed sentence to at most 8 words:
the app also uses these sentences for a "build the sentence from word tiles" exercise and a "what does
this sentence mean" exercise, so each must be a complete, natural sentence (or a short question and
answer) with one clearly right word order. The sentence is `a` + blank + `b` (either may be empty).
`o`: four options in the exact surface form that fits the blank; THE FIRST IS CORRECT. Every wrong
option must make the sentence clearly ungrammatical or nonsensical for this learner; never offer a
wrong option that could also be right. A wrong option that differs from the right one only in a point
of grammar (person, gender, mood, case) is allowed only when that exact point has been taught.
`bn`/`en` translate the completed sentence. Sentences use only known vocabulary and grammar, fully vocalised.

## Quality bar

The person who uses this app will study from it, and a teacher will read it. A wrong vowel mark, a
wrong case or mood ending, or a wrong verb form is a real defect. After the validator passes, re-read
every Arabic word of the story, quiz and gaps once more, slowly, checking tashkil, i'rab and verb
conjugation, then check that each Bangla line reads naturally.

## Your final message

Reply with: the validator's last output line, the count of words, and a short list of anything you
were unsure about (words whose lesson you could not confirm, grammar you avoided, places where the
helper notes, the vocabulary list, the verb database and the book disagreed). Do not paste the JSON.
