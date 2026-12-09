#!/usr/bin/env python3
"""Validate a lesson JSON file (Books 3 to 8). Usage: python3 -I /home/user/pipe/validate.py /home/user/bB/out/lessonNN.json"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import skel, load_index, NLESSONS

AR = re.compile(r'[؀-ۿ]')
HARAKAT = re.compile(r'[ً-ْٰ]')
BN = re.compile(r'[ঀ-৿]')
LAT = re.compile(r'[A-Za-z]')
PUNCT = '«»؟.،:!'
TYPES = set('nvaprcmxu')
WFIELDS = {'ar', 'bn', 'en', 't', 'g', 'pl', 'sg', 'verb', 'pres', 'mas', 'note_en', 'note_bn'}
KFIELDS = {'ar', 'bn', 'en', 'b', 'l', 'sg', 'verb'}
errs = []; warns = []
def E(m): errs.append(m)
def Wn(m): warns.append(m)

def check_ar(s, where, need_harakat=True):
    if not isinstance(s, str) or not s.strip(): E(f'{where}: empty Arabic'); return
    if LAT.search(s) or BN.search(s): E(f'{where}: non-Arabic letters in Arabic text: {s}')
    letters = len(re.findall(r'[ء-ي]', s)); marks = len(HARAKAT.findall(s)); weak = len(re.findall(r'[اوىيآ]', s))
    if need_harakat and letters >= 3 and marks < (letters - weak) * 0.5 and marks < letters * 0.45: E(f'{where}: Arabic is not fully vocalised: {s}')
    if 'ـ' in s: E(f'{where}: remove tatweel (ـ): {s}')
    if re.search(r'[ً-ْ]{2,}', s.replace('ّ', '')): E(f'{where}: two vowel marks in a row: {s}')
    if re.search(r'(^|\s)[ً-ْ]', s): E(f'{where}: vowel mark without a letter: {s}')
def check_bn(s, where):
    if not isinstance(s, str) or not BN.search(s): E(f'{where}: Bangla text missing')
def check_en(s, where):
    if not isinstance(s, str) or not LAT.search(s): E(f'{where}: English text missing')

def main(path):
    d = json.load(open(path, encoding='utf8'))
    for k in ('book', 'lesson', 'title', 'focus', 'words', 'known', 'story', 'quiz', 'gaps'):
        if k not in d: E(f'missing top-level key: {k}')
    if errs: return d
    les, book = d['lesson'], d['book']
    m = re.search(r'/b(\d)/[^/]+/lesson(\d\d)\.json$', os.path.abspath(path))
    if m and (int(m.group(1)) != book or int(m.group(2)) != les): E(f'book/lesson in the file ({book}/{les}) do not match the file path')
    if book not in NLESSONS or not isinstance(les, int) or not (1 <= les <= NLESSONS.get(book, 0)): E('book or lesson number out of range'); return d
    check_en(d['title'].get('en'), 'title.en'); check_bn(d['title'].get('bn'), 'title.bn')
    check_en(d['focus'].get('en'), 'focus.en'); check_bn(d['focus'].get('bn'), 'focus.bn')
    if len(d['title']['en']) > 34: E('title.en longer than 34 characters')
    W, K = d['words'], d['known']
    if set(W) & set(K): E(f'keys in both words and known: {sorted(set(W) & set(K))}')
    idx = [e for e in load_index() if (e['b'], e['l']) < (book, les)]
    have_book = any(e['b'] == book for e in load_index())
    by = {}
    for e in idx: by.setdefault(skel(e['ar']), []).append(e)
    for k, w in W.items():
        if not re.fullmatch(r'[a-z][a-z0-9_]*', k): E(f'words key not lowercase ascii: {k}')
        check_ar(w.get('ar'), f'words.{k}.ar'); check_bn(w.get('bn'), f'words.{k}.bn'); check_en(w.get('en'), f'words.{k}.en')
        if w.get('t') not in TYPES: E(f'words.{k}.t must be one of {sorted(TYPES)}')
        if w.get('t') == 'n' and w.get('g') not in ('m', 'f'): E(f'words.{k}: noun needs g = "m" or "f"')
        for f in ('pl', 'sg', 'verb', 'pres', 'mas'):
            if f in w: check_ar(w[f], f'words.{k}.{f}')
        if w.get('t') == 'v' and not w.get('verb') and not w.get('pres'): Wn(f'words.{k}: a new verb should give "pres" (3rd person masculine singular present), unless it has none')
        if (w.get('pres') or w.get('mas')) and w.get('t') != 'v': E(f'words.{k}: pres/mas only on verbs (t = "v")')
        extra = set(w) - WFIELDS
        if extra: E(f'words.{k}: unknown fields {sorted(extra)}')
        same = [e for e in by.get(skel(w.get('ar', '')), []) if e['ar'] == w.get('ar') and e['t'] != 'm' and w.get('t') != 'm']
        if same: Wn(f'words.{k}: {w["ar"]} is already taught in Book {same[0]["b"]} Lesson {same[0]["l"]} ("{same[0]["en"]}"). Move it to "known" (or drop it) unless this lesson teaches a different word or meaning.')
    for k, w in K.items():
        if not re.fullmatch(r'[a-z][a-z0-9_]*', k): E(f'known key not lowercase ascii: {k}')
        check_ar(w.get('ar'), f'known.{k}.ar'); check_bn(w.get('bn'), f'known.{k}.bn'); check_en(w.get('en'), f'known.{k}.en')
        extra = set(w) - KFIELDS
        if extra: E(f'known.{k}: unknown fields {sorted(extra)}')
        b, l = w.get('b'), w.get('l')
        if not isinstance(b, int) or not isinstance(l, int) or not (1 <= b <= book) or not (1 <= l <= NLESSONS.get(b, 0)) or (b, l) >= (book, les):
            E(f'known.{k}: b/l must be the book and lesson where the word was first taught, earlier than Book {book} Lesson {les}'); continue
        cands = by.get(skel(w.get('ar', '')), [])
        if any((c['b'], c['l']) == (b, l) for c in cands): continue
        exact = [c for c in cands if c['ar'] == w.get('ar')]
        if exact: E(f'known.{k}: {w["ar"]} is first taught in Book {exact[0]["b"]} Lesson {exact[0]["l"]}, not Book {b} Lesson {l}')
        elif cands: Wn(f'known.{k}: {w["ar"]} not found at Book {b} Lesson {l}; similar entries: ' + '; '.join(f'{c["ar"]} "{c["en"]}" Book {c["b"]} Lesson {c["l"]}' for c in cands[:4]))
        elif b < book or have_book: Wn(f'known.{k}: {w["ar"]} is not in the index of Book {b}. Check with find.py that it was really taught; otherwise make it a new word of this lesson or replace it in the story.')
    ars = [w['ar'] for w in W.values()]
    dup = {a for a in ars if ars.count(a) > 1}
    if dup: E(f'duplicate Arabic entries in words: {sorted(dup)}')
    need = [k for k, w in W.items() if w['t'] != 'm']
    if len(need) > 95: Wn(f'{len(need)} new words; keep the list to about 90 (see SPEC)')
    # story
    st = d['story']; t = st.get('title', {})
    check_ar(t.get('ar'), 'story.title.ar'); check_bn(t.get('bn'), 'story.title.bn'); check_en(t.get('en'), 'story.title.en')
    lines = st.get('lines', [])
    if not (8 <= len(lines) <= 26): E(f'story has {len(lines)} lines; need 14 to 24')
    used = set(); ntok = 0
    for i, ln in enumerate(lines):
        check_bn(ln.get('bn'), f'story.lines[{i}].bn'); check_en(ln.get('en'), f'story.lines[{i}].en')
        toks = str(ln.get('ar', '')).split()
        if not toks: E(f'story.lines[{i}].ar empty')
        if len(toks) > 22: E(f'story.lines[{i}] has {len(toks)} words; split it (max 22)')
        for tk in toks:
            ntok += 1
            if tk.count('|') != 1: E(f'story.lines[{i}]: token must be surface|key: {tk}'); continue
            s, ks = tk.split('|')
            core = s.strip(PUNCT)
            check_ar(core, f'story.lines[{i}] token {tk}', need_harakat=len(re.findall(r"[ء-ي]", core)) > 1)
            if re.search(r'[^؀-ۿ]', core): E(f'story.lines[{i}]: stray character inside token: {tk}')
            for k in ks.split('+'):
                if k in W: used.add(k)
                elif k not in K: E(f'story.lines[{i}]: key "{k}" is not in words or known ({tk})')
    unused = [k for k in need if k not in used]
    target = len(need) if len(need) <= 28 else min(45, max(28, int(len(need) * 0.5)))
    if len(need) - len(unused) < target: E(f'story uses {len(need) - len(unused)} of {len(need)} new words; need at least {target}. Unused: {unused}')
    elif unused: Wn(f'story leaves {len(unused)} new words unused (allowed for a long list): {unused}')
    unused_known = [k for k in K if not any(re.search(r'[|+]' + re.escape(k) + r'(?=[+\s]|$)', ln['ar']) for ln in lines)]
    if unused_known: E(f'known entries never used in the story (remove them): {unused_known}')
    # quiz
    q = d['quiz']
    if len(q) != 3: E('quiz needs exactly 3 questions')
    for i, x in enumerate(q):
        check_ar(x.get('q'), f'quiz[{i}].q'); check_bn(x.get('bn'), f'quiz[{i}].bn'); check_en(x.get('en'), f'quiz[{i}].en')
        o = x.get('o', [])
        if len(o) != 4 or len(set(o)) != 4: E(f'quiz[{i}].o needs 4 different options (first = correct)')
        for y in o: check_ar(y, f'quiz[{i}].o', need_harakat=len(y) > 3)
    # gaps
    gs = d['gaps']
    if not (8 <= len(gs) <= 14): E(f'gaps: {len(gs)} items; need 12 to 14')
    for i, x in enumerate(gs):
        if x.get('w') not in W: E(f'gaps[{i}].w "{x.get("w")}" is not a key in words')
        elif W[x['w']]['t'] == 'm': E(f'gaps[{i}].w must not be a name')
        if not (x.get('a') or x.get('b')): E(f'gaps[{i}] needs text before (a) or after (b) the blank')
        for f in ('a', 'b'):
            if x.get(f): check_ar(x[f], f'gaps[{i}].{f}', need_harakat=len(re.findall(r"[ء-ي]", x[f])) > 2)
        o = x.get('o', [])
        if len(o) != 4 or len(set(o)) != 4: E(f'gaps[{i}].o needs 4 different options (first = correct)')
        for y in o: check_ar(y, f'gaps[{i}].o', need_harakat=len(re.findall(r"[ء-ي]", y)) > 2)
        check_bn(x.get('bn'), f'gaps[{i}].bn'); check_en(x.get('en'), f'gaps[{i}].en')
    if len({x.get('w') for x in gs}) < min(8, len(need)): E('gaps should test at least 8 different words')
    for i, x in enumerate(gs):
        n = len((str(x.get('a', '')) + ' X ' + str(x.get('b', ''))).replace('.', ' ').replace('؟', ' ').replace('،', ' ').split()) - 1 + len(str((x.get('o') or [''])[0]).split())
        if n > 9: Wn(f'gaps[{i}] completed sentence has {n} words; keep it to 8 if you can')
    print(f'book {book} lesson {les}: {len(W)} words ({len(need)} non-name), {len(K)} known, {len(lines)} story lines, {ntok} story words, {len(gs)} gaps')
    return d

if __name__ == '__main__':
    try:
        main(sys.argv[1])
    except Exception as ex:
        errs.append(f'could not read file: {ex!r}')
    for w in warns: print('WARN ', w)
    for e in errs: print('ERROR', e)
    print('RESULT:', 'FAIL' if errs else 'PASS')
    sys.exit(1 if errs else 0)
