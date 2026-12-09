# Review pass for one lesson file

You are the second, independent checker of one lesson data file for an Arabic-learning app that
follows the Madinah Arabic Reader, Book 2 (Goodword edition, 13 lessons; the learner has finished Book 1). A different writer produced the file. A learner and a
teacher will read it, so a wrong vowel mark, a wrong case ending, a sentence beyond the learner's
level, or a practice question with two defensible answers is a real defect. Assume there ARE
mistakes and look for them; do not approve by default.

Read first: /home/user/b2/SPEC.md (the rules the file must follow), /home/user/b2/PRIOR.md (what each
lesson teaches), /home/user/b2/BOOK1_WORDS.md and /home/user/b2/INDEX.md (the new words of every lesson of
Book 1 and Book 2, so you know where each word is first taught), then ALL scanned pages of your lesson in
/home/user/b2/book/lessonNN/ (the first or last page may belong to a neighbouring lesson), then the file
/home/user/b2/out/lessonNN.json.

Check, in this order, and FIX what is wrong directly in the JSON file with small edits:

1. Word list against the book: every new word of the lesson is present (the book's new-words box and
   the lesson texts are the authority); spelling and tashkil match the book; type and gender are
   right; Bangla and English meanings are right and natural. A word that BOOK1_WORDS.md or INDEX.md shows as new in an
   EARLIER lesson must not be new here (move it to "known" if the story uses it, else delete it). Do
   not add a word that INDEX.md shows as new in a LATER lesson unless the pages prove it belongs here;
   if so, say it in your report instead of moving it.
2. "known": each entry's `b` and `l` equal the book and lesson where BOOK1_WORDS.md / INDEX.md first list
   that word; spelling matches. Plural entries of known words carry `sg`; verb entries carry `verb`
   (3rd person masculine singular past).
3. Story, word by word: full correct tashkil; every case ending justified by the grammar; idafah,
   prepositions, diptotes, sun/moon letters, hamzat al-wasl, gender agreement; مِنَ / عَنِ before ال.
   Each token's key points to the right entry and joined words list all their parts.
4. Scope: no vocabulary and no grammar beyond Book 1 plus lessons 1 to N of this book (see PRIOR.md;
   check verb persons, plurals, duals, numbers and agreement carefully). If a sentence uses
   something not yet taught, rewrite that sentence within scope (keeping the plot), and keep the
   story's coverage of new words (re-run the validator).
5. Translations: each `bn` and `en` line says what the Arabic says; Bangla reads naturally.
6. Quiz: the first option is correct according to the story; the others are clearly wrong.
7. Gaps: with the first option the sentence is correct, fully vocalised Arabic within scope, a complete
   natural sentence of at most about 8 words with one clearly right word order (the app also asks the
   learner to rebuild it from word tiles); each of
   the other three options makes it ungrammatical or nonsensical for a beginner. If any wrong
   option could be defended as correct, replace that option. `w` is the word really being tested.
8. `title` and `focus` describe the lesson correctly; the tiny Arabic examples in `focus` are right.

Rules: keep the file's structure and existing keys (other data refers to them); keep edits minimal;
do not rewrite a story that is correct; do not create other files under /home/user/b2. After editing,
run `python3 -I /home/user/b2/validate.py /home/user/b2/out/lessonNN.json` until RESULT: PASS.

Final message: the validator's last line, then a numbered list of every change you made as
"where: before → after (reason)", then anything you doubt but left unchanged. If you found nothing
to change in a category, say so in one line. Do not paste the whole file.

## Extra notes for Book 2

- After the writers finished, words that two lessons both listed as new were given to the EARLIER
  lesson and turned into `known` entries in the later one (INDEX.md shows the result). Do not move a
  word back; if the pages clearly show it belongs to another lesson, say so in your report.
- A wrong gap option that differs from the right one only by a case ending or by gender is acceptable
  only when that exact point of grammar has been taught by this lesson; otherwise replace it.
- Keep every gap sentence usable for the "build the sentence from tiles" exercise: complete, natural,
  at most about 8 words, one clearly right word order.
- A file must keep 8 to 14 gaps; if you delete one, you may write a replacement that tests a new word.
