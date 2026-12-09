#!/usr/bin/env python3
"""Look up Arabic words: where the app first teaches them, and the verb database entry.
Usage: python3 -I /home/user/pipe/find.py كتاب ذهب "في"   (vowel marks optional, any number of words)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import skel, load_index, load_verbs

idx, verbs = load_index(), load_verbs()
by = {}
for e in idx:
    for f in ('ar', 'pl', 'sg', 'pres'):
        if e.get(f):
            for part in e[f].replace('،', ' ').split():
                by.setdefault(skel(part), []).append((f, e))
            by.setdefault(skel(e[f]), []).append((f, e))
for q in sys.argv[1:]:
    s = skel(q)
    seen, hits = set(), []
    for f, e in by.get(s, []):
        k = (e['b'], e['l'], e['key'])
        if k not in seen:
            seen.add(k)
            hits.append((e['b'], e['l'], f, e))
    print('==', q)
    if not hits:
        print('   not in the index of finished lessons')
    for b, l, f, e in sorted(hits, key=lambda h: (h[0], h[1])):
        print('   Book %d Lesson %d | key %s | %s%s | %s | %s' % (b, l, e['key'], e['ar'], '' if f == 'ar' else ' (matched its %s %s)' % (f, e[f]), e['en'], e['bn']))
    for v in verbs.get(s, []):
        print('   VERB DATABASE: past %s | present %s | masdar %s | command %s | %s | %s' % (v['past'], v['present'], v['masdar'], v['command'], v['meaning_en'], v['meaning_bn']))
