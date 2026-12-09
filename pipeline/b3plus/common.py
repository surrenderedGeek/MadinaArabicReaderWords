"""Shared helpers for the lesson pipeline (Books 3 to 8)."""
import json, os, re

PIPE = os.path.dirname(os.path.abspath(__file__))
NLESSONS = {1: 10, 2: 13, 3: 10, 4: 10, 5: 11, 6: 5, 7: 6, 8: 7}
HARAKAT = re.compile('[ً-ْٰـ]')


def skel(s):
    """Consonant skeleton used to match words whatever their vowel marks or article."""
    s = HARAKAT.sub('', s or '')
    s = s.replace('ٱ', 'ا').replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا')
    s = re.sub('[^ء-ي ]', '', s).strip()
    if s.startswith('ال') and len(s) > 4:
        s = s[2:]
    return s


def load_index():
    p = os.path.join(PIPE, 'index.json')
    return json.load(open(p, encoding='utf8')) if os.path.exists(p) else []


def load_verbs():
    p = '/mnt/project-files/madinah-verb-lab/madinah-verbs.json'
    out = {}
    try:
        for v in json.load(open(p, encoding='utf8'))['verbs']:
            out.setdefault(skel(v['past']), []).append(v)
    except Exception:
        pass
    return out
