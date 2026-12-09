# Review pass for one lesson file

You are the second, independent checker of one lesson data file for an Arabic-learning app that
follows the Madinah Arabic Reader, Book 1. A different writer produced the file. A learner and a
teacher will read it, so a wrong vowel mark, a wrong case ending, a sentence beyond the learner's
level, or a practice question with two defensible answers is a real defect. Assume there ARE
mistakes and look for them; do not approve by default.

Read first: /home/user/b1/SPEC.md (the rules the file must follow), /home/user/b1/PRIOR.md (what each
lesson teaches), /home/user/b1/INDEX.md (the new words of every lesson, so you know where each word
is first taught), then ALL scanned pages of your lesson in /home/user/b1/book/lessonNN/, then the file
/home/user/b1/out/lessonNN.json.

Check, in this order, and FIX what is wrong directly in the JSON file with small edits:

1. Word list against the book: every new word of the lesson is present (the book's new-words box and
   the lesson texts are the authority); spelling and tashkil match the book; type and gender are
   right; Bangla and English meanings are right and natural. A word that INDEX.md shows as new in an
   EARLIER lesson must not be new here (move it to "known" if the story uses it, else delete it). Do
   not add a word that INDEX.md shows as new in a LATER lesson unless the pages prove it belongs here;
   if so, say it in your report instead of moving it.
2. "known": each entry's `l` equals the lesson where INDEX.md first lists that word; spelling matches.
3. Story, word by word: full correct tashkil; every case ending justified by the grammar; idafah,
   prepositions, diptotes, sun/moon letters, hamzat al-wasl, gender agreement; مِنَ / عَنِ before ال.
   Each token's key points to the right entry and joined words list all their parts.
4. Scope: no vocabulary and no grammar beyond lessons 1 to N of this book. If a sentence uses
   something not yet taught, rewrite that sentence within scope (keeping the plot), and keep the
   story's coverage of new words (re-run the validator).
5. Translations: each `bn` and `en` line says what the Arabic says; Bangla reads naturally.
6. Quiz: the first option is correct according to the story; the others are clearly wrong.
7. Gaps: with the first option the sentence is correct, fully vocalised Arabic within scope; each of
   the other three options makes it ungrammatical or nonsensical for a beginner. If any wrong
   option could be defended as correct, replace that option. `w` is the word really being tested.
8. `title` and `focus` describe the lesson correctly; the tiny Arabic examples in `focus` are right.

Rules: keep the file's structure and existing keys (other data refers to them); keep edits minimal;
do not rewrite a story that is correct; do not create other files under /home/user/b1. After editing,
run `python3 -I /home/user/b1/validate.py /home/user/b1/out/lessonNN.json` until RESULT: PASS.

Final message: the validator's last line, then a numbered list of every change you made as
"where: before → after (reason)", then anything you doubt but left unchanged. If you found nothing
to change in a category, say so in one line. Do not paste the whole file.
