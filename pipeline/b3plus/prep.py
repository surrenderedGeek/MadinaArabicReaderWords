#!/usr/bin/env python3
"""Render lesson pages for Readers 3-8 and split the classic Book 2 vocabulary list."""
import subprocess, os, re
BOOKS = {3: (4, [3,15,23,36,42,51,64,77,81,96], 108), 4: (4, [3,15,23,26,37,44,58,68,77,84], 96),
         5: (4, [3,15,16,25,33,41,51,68,84,96,104], 112), 6: (4, [4,39,56,80,92], 112),
         7: (1, [3,12,22,31,49,56], 74), 8: (2, [3,15,27,35,58,72,87], 107)}
for b, (off, starts, last) in BOOKS.items():
    root = '/home/user/b%d' % b
    for d in ('book', 'out', 'scout', 'vocab'): os.makedirs(root + '/' + d, exist_ok=True)
    for i, s in enumerate(starts):
        a = s + off; e = (starts[i + 1] + off) if i + 1 < len(starts) else last
        d = '%s/book/lesson%02d' % (root, i + 1); os.makedirs(d, exist_ok=True)
        if not os.listdir(d):
            subprocess.run(['pdftoppm', '-r', '95', '-png', '-f', str(a), '-l', str(e), '/home/user/books/reader%d.pdf' % b, d + '/page'], check=True)
        print(b, i + 1, a, e, len(os.listdir(d)))
# classic Book 2 vocabulary (English glosses) -> Readers 3, 4, 5
txt = open('/home/user/b1/vocab/all.txt', encoding='utf8').read().split('\n')
s = next(i for i, l in enumerate(txt) if '(Madinah book 2)' in l)
e = next((i for i, l in enumerate(txt) if '(Madinah book 3)' in l), len(txt))
chunks = {}; cur = None
for l in txt[s:e]:
    m = re.match(r'\s*Lesson (\d+) [Vv]ocabulary', l)
    if m: cur = int(m.group(1)); chunks[cur] = []; continue
    if cur and l.strip() and re.search('[A-Za-z]', l): chunks[cur].append(l.strip())
print('classic book 2 lessons with glosses:', sorted(chunks), 'end', e)
for cl, lines in chunks.items():
    b, n = (3, cl) if cl <= 10 else (4, cl - 10) if cl <= 20 else (5, cl - 20)
    open('/home/user/b%d/vocab/lesson%02d.txt' % (b, n), 'w', encoding='utf8').write('\n'.join(lines) + '\n')
