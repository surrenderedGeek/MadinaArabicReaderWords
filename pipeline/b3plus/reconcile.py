#!/usr/bin/env python3
"""Reconcile one book after its writers (or reviewers) finish.
- a word that an earlier lesson (any finished book, or this book) already teaches is removed from
  `words` (moved to `known` if the story uses it); gaps that tested it are dropped
- every `known` entry gets the book/lesson where the word is really first taught
- known words that no earlier lesson teaches are reported as ORPHANS
Writes notes for the reviewers to /home/user/bB/notes/lessonNN.md.
Usage: reconcile.py B [--final]   (--final: do not back up, write notes to notes2/)"""
import glob, json, os, re, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import skel, NLESSONS, PIPE
B = int(sys.argv[1]); final = '--final' in sys.argv
root = '/home/user/b%d' % B; out = root + '/out'
ndir = root + ('/notes2' if final else '/notes'); os.makedirs(ndir, exist_ok=True)
if not final and not os.path.exists(root + '/out_gen1'):
    shutil.copytree(out, root + '/out_gen1')
MARK = 'ً-ْٰ'
def core(ar):
    s = (ar or '').strip().replace('\u0640', '')
    if s.startswith('\u0627\u0644') and len(re.sub('[^\u0621-\u064a]', '', s)) > 4:
        s = re.sub('^\u0627\u0644\u0652?', '', s)
        s = re.sub('^(.)([%s]*)\u0651' % MARK, r'\1\2', s)   # sun-letter shaddah
    s = re.sub('[\u064b-\u0650\u0652]+$', '', s)            # final case vowel / tanwin (not shaddah)
    s = s.replace('\u0623', '\u0627').replace('\u0625', '\u0627')
    return s
STOP = set('a an the to of he she it they you i we is are was his her my your (m) (f) m f sg pl for in on at with and or'.split())
def gl(en): return {w for w in re.findall('[a-z]+', en.lower()) if w not in STOP}
idx = [e for e in json.load(open(PIPE + '/index.json', encoding='utf8')) if e['b'] < B]
by_ar, by_core, by_skel = {}, {}, {}
def add(e):
    by_ar.setdefault(e['ar'], []).append(e); by_core.setdefault(core(e['ar']), []).append(e); by_skel.setdefault(skel(e['ar']), []).append(e)
for e in idx: add(e)
total = {'dup': 0, 'fix': 0, 'orphan': 0}
for n in range(1, NLESSONS[B] + 1):
    f = '%s/lesson%02d.json' % (out, n)
    d = json.load(open(f, encoding='utf8')); W, K = d['words'], d['known']; notes = []
    story = ' '.join(l['ar'] for l in d['story']['lines'])
    used = lambda k: re.search(r'[|+]' + re.escape(k) + r'(?=[+\s]|$)', story) is not None
    for k in list(W):
        w = W[k]
        m = [e for e in by_ar.get(w['ar'], []) if (e['t'] == 'm') == (w['t'] == 'm')]
        if not m and w['t'] != 'm' and not w.get('verb') and not w.get('sg'): m = [e for e in by_core.get(core(w['ar']), []) if e['t'] != 'm' and gl(w['en']) & gl(e['en'])]
        if m and (w['t'] == 'm' or gl(w['en']) & gl(m[0]['en']) or not gl(w['en']) or not gl(m[0]['en'])):
            e = m[0]; total['dup'] += 1
            gone = [g for g in d['gaps'] if g['w'] == k]
            d['gaps'] = [g for g in d['gaps'] if g['w'] != k]
            if used(k):
                K[k] = {'ar': w['ar'], 'bn': w['bn'], 'en': w['en'], 'b': e['b'], 'l': e['l']}
                for x in ('sg', 'verb'):
                    if w.get(x): K[k][x] = w[x]
            del W[k]
            notes.append('- DUPLICATE removed from words: `%s` %s ("%s") is already taught in Book %d Lesson %d; %s%s' % (k, w['ar'], w['en'], e['b'], e['l'], 'kept in known' if k in K else 'deleted (story did not use it)', '; %d gap(s) testing it dropped' % len(gone) if gone else ''))
        elif m:
            notes.append('- SAME SPELLING, other meaning, kept as new: `%s` %s "%s" (Book %d Lesson %d has "%s"). Check that this is right.' % (k, w['ar'], w['en'], m[0]['b'], m[0]['l'], m[0]['en']))
        else:
            near = [] if (w.get('verb') or w.get('sg')) else [e for e in by_skel.get(skel(w['ar']), []) if e['t'] == w['t'] != 'm' and (gl(w['en']) & gl(e['en']))]
            if near: notes.append('- POSSIBLE DUPLICATE, kept as new: `%s` %s "%s" looks like %s "%s" of Book %d Lesson %d. If it is the same word (not a new form this lesson teaches), move it to known.' % (k, w['ar'], w['en'], near[0]['ar'], near[0]['en'], near[0]['b'], near[0]['l']))
    for k, w in K.items():
        m = by_ar.get(w['ar']) or by_core.get(core(w['ar'])) or []
        if not m:
            c = by_skel.get(skel(w['ar']), [])
            c2 = [e for e in c if gl(w['en']) & gl(e['en'])]
            m = c2 if c2 else []
        if m:
            same = [e for e in m if (e['b'], e['l']) == (w.get('b'), w.get('l'))]
            e = same[0] if same else m[0]
            if (w.get('b'), w.get('l')) != (e['b'], e['l']):
                notes.append('- known `%s` %s: lesson corrected from Book %s Lesson %s to Book %d Lesson %d' % (k, w['ar'], w.get('b'), w.get('l'), e['b'], e['l'])); total['fix'] += 1
                w['b'], w['l'] = e['b'], e['l']
        else:
            total['orphan'] += 1
            c = by_skel.get(skel(w['ar']), [])
            notes.append('- ORPHAN known word: `%s` %s "%s" (claimed Book %s Lesson %s) is not taught as a new word by any earlier lesson.%s' % (k, w['ar'], w['en'], w.get('b'), w.get('l'), (' Similar: ' + '; '.join('%s "%s" B%dL%d' % (e['ar'], e['en'], e['b'], e['l']) for e in c[:3])) if c else ''))
    for k, w in W.items():
        e = {'b': B, 'l': n, 'key': k, 'ar': w['ar'], 'en': w['en'], 'bn': w['bn'], 't': w['t']}
        add(e)
    if len(d['gaps']) < 12: notes.append('- GAPS: only %d left; write new ones to bring the file back to 12 to 14.' % len(d['gaps']))
    json.dump(d, open(f, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    r = subprocess.run(['python3', '-I', PIPE + '/validate.py', f], capture_output=True, text=True).stdout.strip().split('\n')
    open('%s/lesson%02d.md' % (ndir, n), 'w', encoding='utf8').write('# Notes for the reviewer of Book %d Lesson %d\n\n## Changes made by the reconciliation script, and open points\n%s\n\n## Validator output now\n%s\n' % (B, n, '\n'.join(notes) or '(none)', '\n'.join(r)))
    print('L%02d' % n, len(W), 'words', len(K), 'known', len(d['gaps']), 'gaps |', sum('DUPLICATE removed' in x for x in notes), 'dup', sum('ORPHAN' in x for x in notes), 'orphan |', r[-1])
print(total)
