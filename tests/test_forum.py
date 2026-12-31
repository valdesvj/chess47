#!/usr/bin/env python3
"""tests/test_forum.py - build/forum/*.p47u (the files for the forum and the C47's PROGRAMS folder): their steps
(the '@' lines, the comments after ';' and the indentation taken away) are exactly those of build/NAME.txt, so rejig
gives the same .p47; no line starts with ';' or '#' (rejig would make it a REM step); the header: Index, Author,
Version, Source, then the narrative of tools/forum/NAME.txt (what it does, how to use it, what it changes, the
programs and labels) before the first step; the source's comments as '@' lines among the steps.
  python3 tools/build_chess47.py && python3 tests/test_forum.py"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = ('CHESS47',)
FAIL = []


def check(ok, what):
    print('  %s  %s' % ('ok  ' if ok else 'FAIL', what))
    if not ok:
        FAIL.append(what)


REFUSED = re.compile(r"\b(canon\w*|bless\w*|oracles?|dumps?|dumped|dumping|stand|stands|standing|carry|carries|carrying|carried"
                     r"|pin|pins|pinned|pinning|rest|reads|tells|says|knows|thinks|believes|sees|wants|expects|lives|looks for"
                     r"|hold|holds|holding|learns|decides|understands|lies|simply|just|of course|note that|actually|basically"
                     r"|better still)\b", re.I)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from build_forum import HISTORY_KEPT

for name in NAMES:
    print('==', name)
    lines = open(os.path.join(ROOT, 'build', 'forum', name + '.p47u'), encoding='utf-8').read().split('\n')
    plain = [s for s in open(os.path.join(ROOT, 'build', name + '.txt'), encoding='utf-8').read().split('\n') if s.strip()]
    body = [ln for ln in lines if ln.strip() and not ln.startswith('@')]
    first = lines.index(body[0])
    head = [ln for ln in lines[:first] if ln.startswith('@')]
    check(all(not ln.lstrip().startswith((';', '#')) for ln in body), 'no line starts with ; or # (no REM steps)')
    check(all(ln.startswith('@') or not ln.lstrip().startswith('@') for ln in lines), "the '@' lines start in column 1")
    steps = [ln.split(';', 1)[0].strip() for ln in body]
    check(steps == plain, 'the steps are those of build/%s.txt (%d)' % (name, len(plain)))
    for f in ('Index', 'Author', 'Version', 'Source'):
        check(any(re.match(r'@ %s: +\S' % f, h) for h in head), '@ %s:' % f)
    for part in ('What it is', 'How to use it', 'What it changes on your calculator', 'Programs and labels'):
        check(any(h.startswith('@ ---- %s ----' % part) for h in head), 'the narrative before the steps: %s' % part)
    inside = sum(1 for ln in lines[first:] if ln.startswith('@ '))
    check(inside > len(body) // 50, "%d comment lines ('@') among the %d steps" % (inside, len(body)))
    # c43's AGENTS.md (8.1, 8.3): its refused words and machine verbs, in prose and comments; no version history
    com = [ln for ln in lines if ln.startswith('@') and not ln.startswith('@ Tested:')]
    bad = [ln for ln in com if REFUSED.search(ln)]
    check(not bad, "no word AGENTS.md refuses in the comments%s" % (': ' + bad[0][:90] if bad else ''))
    hist = [ln for ln in com if re.search(r'\bv\d+\.\d+', ln) and not any(k in ln for k in HISTORY_KEPT)]
    check(not hist, "no version history in the comments%s" % (': ' + hist[0][:90] if hist else ''))
print('ALL OK' if not FAIL else '%d FAILED' % len(FAIL))
sys.exit(1 if FAIL else 0)
