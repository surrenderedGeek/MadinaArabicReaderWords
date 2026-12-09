#!/usr/bin/env python3
"""Write /home/user/bB/PRIOR.md: grammar taught by every lesson of the earlier Readers. Usage: mkprior.py B"""
import re, sys, os
B = int(sys.argv[1])
N = {3: 10, 4: 10, 5: 11, 6: 5, 7: 6, 8: 7}
old = open('/home/user/b2/PRIOR.md', encoding='utf8').read()
old = old.split('A story for Book 2 lesson N')[0].replace('## Reader Book 2 (this book)', '## Reader Book 2').replace('(already finished by the learner)', '')
out = ['# What each lesson of the EARLIER Readers teaches (summaries; rough notes made from the pages)', '',
       'The lessons of your own Reader are not in this file: read /home/user/b%d/scout/lessonMM.md for those.' % B, '',
       old.split('\n', 1)[1].strip(), '',
       'At the end of Reader 2 the learner knows only these verb forms: the past tense of ذَهَبَ، خَرَجَ، جَلَسَ and a few',
       'others in all persons except the dual (ذَهَبَ، ذَهَبَتْ، ذَهَبُوا، ذَهَبْنَ، ذَهَبْتَ، ذَهَبْتِ، ذَهَبْتُمْ، ذَهَبْتُنَّ، ذَهَبْتُ، ذَهَبْنَا),',
       'and the fixed present forms أُحِبُّ and تُحِبُّ. No other present tense, no imperative, no negation of verbs.', '']
for b in range(3, B):
    out.append('## Reader Book %d' % b); out.append('')
    for n in range(1, N[b] + 1):
        t = open('/home/user/b%d/scout/lesson%02d.md' % (b, n), encoding='utf8').read()
        m = re.search(r'## Topic\s*(.*?)## Grammar taught\s*(.*?)(?=\n## )', t, re.S)
        out.append('### Book %d Lesson %d' % (b, n))
        out.append('Topic: ' + ' '.join(m.group(1).split()))
        out.append(m.group(2).strip()); out.append('')
open('/home/user/b%d/PRIOR.md' % B, 'w', encoding='utf8').write('\n'.join(out) + '\n')
print('b%d/PRIOR.md' % B, len('\n'.join(out).encode()), 'bytes')
