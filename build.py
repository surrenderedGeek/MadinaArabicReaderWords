#!/usr/bin/env python3
"""Build the Madinah app.

Reads lesson files (lessons/b<book>/lessonNN.json) and writes data/b<book>.js,
then writes index.html = src.html with /*DATA*/ replaced by data.js.

Usage: python3 -I build.py <lessons_dir> <book> [<verbs_json> <verb_images_dir>]
"""
import json, glob, os, re, sys, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
lessons_dir, book = sys.argv[1], int(sys.argv[2])
verbs_json = sys.argv[3] if len(sys.argv) > 3 else None
img_dir = sys.argv[4] if len(sys.argv) > 4 else None

HARAKAT = re.compile('[ً-ْٰـ]')
strip = lambda s: HARAKAT.sub('', s).replace('ٱ', 'ا').replace('أ', 'ا').replace('إ', 'ا')

verbs = {}
if verbs_json:
    for v in json.load(open(verbs_json, encoding='utf-8'))['verbs']:
        verbs.setdefault(v['past'], v)
        verbs.setdefault(strip(v['past']), v)

def tokens(line):
    out = []
    for tok in line.split():
        if '|' in tok:
            s, ks = tok.rsplit('|', 1)
            out.append([s, [k for k in ks.split('+') if k]])
        else:
            out.append([tok, []])
    return out

LESSONS, VB, imgs = [], {}, set()
for f in sorted(glob.glob(os.path.join(lessons_dir, 'lesson*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    words = {}
    for k, w in d['words'].items():
        o = {'ar': w['ar'], 'bn': w['bn'], 'en': w['en'], 't': w['t']}
        for a, b in (('g', 'g'), ('pl', 'pl'), ('sg', 'sg'), ('verb', 'verb'), ('pres', 'pr'), ('mas', 'ms'), ('note_en', 'ne'), ('note_bn', 'nb')):
            if w.get(a):
                o[b] = w[a]
        words[k] = o
        base = w.get('verb')
        if not base and w['t'] == 'v' and (verbs.get(w['ar']) or verbs.get(strip(w['ar']))):
            base = o['verb'] = w['ar']
        if base and base not in VB:
            v = verbs.get(base) or verbs.get(strip(base))
            if v:
                e = {'past': v['past'], 'pres': v['present'], 'cmd': v['command'], 'neg': v['prohibition'],
                     'mas': v['masdar'], 'bab': v['bab'], 'kind': v.get('kind_en', ''), 'q': v.get('quran_count', 0),
                     'bn': v['meaning_bn'], 'en': v['meaning_en'], 'ex': v.get('example')}
                img = v.get('image')
                if img and img_dir and os.path.exists(os.path.join(img_dir, img)):
                    e['img'] = img
                    imgs.add(img)
                VB[base] = e
    lines = [{'t': tokens(l['ar']), 'bn': l['bn'], 'en': l['en']} for l in d['story']['lines']]
    used = {k for l in lines for _, ks in l['t'] for k in ks}
    for l in lines:
        for s, ks in l['t']:
            for k in ks:
                assert k in words or k in d['known'], (f, k)
    for g in d['gaps']:
        assert g['w'] in words and words[g['w']]['t'] != 'm', (f, g['w'])
    new = [k for k, w in words.items() if w['t'] != 'm']
    LESSONS.append({'b': book, 'n': d['lesson'], 'title': d['title'], 'focus': d['focus'], 'words': words,
                    'known': {k: {a: w[a] for a in ('ar', 'bn', 'en', 'b', 'l') if a in w} for k, w in d['known'].items()}, 'st': d['story']['title'], 'lines': lines, 'quiz': d['quiz'],
                    'gaps': d['gaps'], 'used': sum(1 for k in new if k in used)})
    print('lesson', d['lesson'], 'words', len(new), 'in story', LESSONS[-1]['used'], 'names', len(words) - len(new))

os.makedirs(os.path.join(HERE, 'data'), exist_ok=True)
js = ('window.LESSONS=(window.LESSONS||[]).concat(' + json.dumps(LESSONS, ensure_ascii=False, separators=(',', ':')) + ');\n'
      'window.VB=Object.assign(window.VB||{},' + json.dumps(VB, ensure_ascii=False, separators=(',', ':')) + ');\n')
assert '</script' not in js.lower()
open(os.path.join(HERE, 'data', 'b%d.js' % book), 'w', encoding='utf-8').write(js)
print('data/b%d.js' % book, len(js.encode()), 'bytes; verbs:', list(VB), 'images:', sorted(imgs))

if img_dir:
    os.makedirs(os.path.join(HERE, 'verb-images'), exist_ok=True)
    for i in imgs:
        shutil.copy(os.path.join(img_dir, i), os.path.join(HERE, 'verb-images', i))

src = open(os.path.join(HERE, 'src.html'), encoding='utf-8').read()
data = open(os.path.join(HERE, 'data.js'), encoding='utf-8').read()
assert '/*DATA*/' in src
tags = '\n'.join('<script src="data/%s"></script>' % os.path.basename(f) for f in sorted(glob.glob(os.path.join(HERE, 'data', 'b[0-9].js'))))
assert '<!--BOOKS-->' in src
open(os.path.join(HERE, 'index.html'), 'w', encoding='utf-8').write(src.replace('/*DATA*/', data).replace('<!--BOOKS-->', tags))
print('index.html written')
