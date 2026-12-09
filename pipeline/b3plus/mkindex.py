#!/usr/bin/env python3
"""Build index.json and words/bN.md from finished lesson files.
Usage: python3 -I mkindex.py 1:/home/user/app/lessons/b1 2:/home/user/app/lessons/b2 3:/home/user/b3/out ..."""
import glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import PIPE

idx = []
os.makedirs(os.path.join(PIPE, 'words'), exist_ok=True)
for arg in sys.argv[1:]:
    b, d = arg.split(':', 1)
    b = int(b)
    md = ['# Words the app teaches in Reader Book %d (key | Arabic | meaning)' % b, '']
    for f in sorted(glob.glob(os.path.join(d, 'lesson*.json'))):
        L = json.load(open(f, encoding='utf8'))
        md.append('## Book %d Lesson %d: %s' % (b, L['lesson'], L['title']['en']))
        for k, w in L['words'].items():
            e = {'b': b, 'l': L['lesson'], 'key': k, 'ar': w['ar'], 'en': w['en'], 'bn': w['bn'], 't': w['t']}
            for x in ('pl', 'sg', 'verb', 'pres', 'mas', 'g'):
                if w.get(x):
                    e[x] = w[x]
            idx.append(e)
            extra = ''.join(' (%s %s)' % (n, w[x]) for x, n in (('pl', 'pl.'), ('sg', 'from'), ('verb', 'form of'), ('pres', 'present')) if w.get(x))
            md.append('%s | %s%s | %s%s' % (k, w['ar'], extra, w['en'], ' [name]' if w['t'] == 'm' else ''))
        md.append('')
    open(os.path.join(PIPE, 'words', 'b%d.md' % b), 'w', encoding='utf8').write('\n'.join(md))
    print('book', b, 'words', sum(1 for e in idx if e['b'] == b))
json.dump(idx, open(os.path.join(PIPE, 'index.json'), 'w', encoding='utf8'), ensure_ascii=False)
print('index.json', len(idx), 'entries')
