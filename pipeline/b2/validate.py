#!/usr/bin/env python3
"""Validate a lesson JSON file. Usage: python3 -I validate.py out/lessonNN.json"""
import json, re, sys
AR = re.compile(r'[؀-ۿ]')
HARAKAT = re.compile(r'[ً-ْٰ]')
BN = re.compile(r'[ঀ-৿]')
LAT = re.compile(r'[A-Za-z]')
PUNCT = '«»؟.،:!'
TYPES = set('nvaprcmxu')
errs = []; warns = []
def E(m): errs.append(m)
def Wn(m): warns.append(m)

def check_ar(s, where, need_harakat=True):
    if not isinstance(s, str) or not s.strip(): E(f'{where}: empty Arabic'); return
    if LAT.search(s) or BN.search(s): E(f'{where}: non-Arabic letters in Arabic text: {s}')
    letters = len(re.findall(r'[ء-ي]', s)); marks = len(HARAKAT.findall(s))
    if need_harakat and letters >= 3 and marks < letters * 0.45: E(f'{where}: Arabic is not fully vocalised: {s}')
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
    les = d['lesson']
    if d.get('book') != 2: E('book must be 2')
    check_en(d['title'].get('en'), 'title.en'); check_bn(d['title'].get('bn'), 'title.bn')
    check_en(d['focus'].get('en'), 'focus.en'); check_bn(d['focus'].get('bn'), 'focus.bn')
    if len(d['title']['en']) > 34: E('title.en longer than 34 characters')
    W, K = d['words'], d['known']
    if set(W) & set(K): E(f'keys in both words and known: {sorted(set(W) & set(K))}')
    for k, w in W.items():
        if not re.fullmatch(r'[a-z][a-z0-9_]*', k): E(f'words key not lowercase ascii: {k}')
        check_ar(w.get('ar'), f'words.{k}.ar'); check_bn(w.get('bn'), f'words.{k}.bn'); check_en(w.get('en'), f'words.{k}.en')
        if w.get('t') not in TYPES: E(f'words.{k}.t must be one of {sorted(TYPES)}')
        if w.get('t') == 'n' and w.get('g') not in ('m', 'f'): E(f'words.{k}: noun needs g = "m" or "f"')
        if 'pl' in w: check_ar(w['pl'], f'words.{k}.pl')
        if 'sg' in w: check_ar(w['sg'], f'words.{k}.sg')
        if 'verb' in w: check_ar(w['verb'], f'words.{k}.verb')
        extra = set(w) - {'ar', 'bn', 'en', 't', 'g', 'pl', 'sg', 'verb', 'note_en', 'note_bn'}
        if extra: E(f'words.{k}: unknown fields {sorted(extra)}')
    for k, w in K.items():
        if not re.fullmatch(r'[a-z][a-z0-9_]*', k): E(f'known key not lowercase ascii: {k}')
        check_ar(w.get('ar'), f'known.{k}.ar'); check_bn(w.get('bn'), f'known.{k}.bn'); check_en(w.get('en'), f'known.{k}.en')
        b = w.get('b')
        if b not in (1, 2): E(f'known.{k}.b must be 1 or 2 (the book where the word was first taught)')
        elif b == 2 and (not isinstance(w.get('l'), int) or not (1 <= w['l'] < les)): E(f'known.{k}.l must be a Book 2 lesson number below {les}')
        elif b == 1 and (not isinstance(w.get('l'), int) or not (1 <= w['l'] <= 10)): E(f'known.{k}.l must be a Book 1 lesson number 1 to 10')
    ars = [w['ar'] for w in W.values()]
    dup = {a for a in ars if ars.count(a) > 1}
    if dup: E(f'duplicate Arabic entries in words: {sorted(dup)}')
    # story
    st = d['story']; t = st.get('title', {})
    check_ar(t.get('ar'), 'story.title.ar'); check_bn(t.get('bn'), 'story.title.bn'); check_en(t.get('en'), 'story.title.en')
    lines = st.get('lines', [])
    if not (8 <= len(lines) <= 26): E(f'story has {len(lines)} lines; need 8 to 26')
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
    need = [k for k, w in W.items() if w['t'] != 'm']
    unused = [k for k in need if k not in used]
    target = len(need) if len(need) <= 28 else min(45, max(28, int(len(need) * 0.5)))
    if len(need) - len(unused) < target: E(f'story uses {len(need) - len(unused)} of {len(need)} new words; need at least {target}. Unused: {unused}')
    elif unused: Wn(f'story leaves {len(unused)} new words unused (allowed for a long list): {unused}')
    unused_known = [k for k in K if not any(('|' + k) in ln['ar'] or ('+' + k) in ln['ar'] for ln in lines)]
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
    if not (8 <= len(gs) <= 14): E(f'gaps: {len(gs)} items; need 8 to 14')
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
    print(f'lesson {les}: {len(W)} words ({len(need)} non-name), {len(K)} known, {len(lines)} story lines, {ntok} story words, {len(gs)} gaps')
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
