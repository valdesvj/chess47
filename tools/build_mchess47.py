#!/usr/bin/env python3
"""Build MCHESS47 (MicroChess 47, experimental) from programs_rem/MCHESS47.txt with tools/build_chess47.py's steps:
the marker REM ==== GLYPHS (python/layout.py), the macros (DEF / USE), the named labels numbered, the STRUCT commands
checked and numbered, the REM lines and the indentation off.
Files: programs/MCHESS47.txt, build/MCHESS47.txt (the calculator file, to convert with rejig),
listings/MCHESS47_doc.txt (numbered steps with comments), listings/MCHESS47_labels.txt.
  python3 tools/build_mchess47.py"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_chess47 as B                                       # noqa: E402

ROOT, NAME = B.ROOT, 'MCHESS47'
LABEL = 'MCHES47'                # the global label (v0.2.0): at most 7 characters for rejig; the files keep NAME


def build():
    src = os.path.join(ROOT, 'programs_rem', NAME + '.txt')
    lines = B.macros(B.fill([ln.rstrip() for ln in open(src, encoding='utf-8')]))
    steps = B.source_steps(lines)
    numeric, num = B.resolve(steps)
    numeric = B.structures(numeric)
    if [s for s in steps if s.startswith('LBL "')] != ['LBL "%s"' % LABEL] or steps.count('END') != 1:
        raise SystemExit('one program, %s' % LABEL)
    listing, n = [], 0
    for ln in lines:
        if not ln.strip():
            continue
        ind = ln[:len(ln) - len(ln.lstrip())]
        if ln.lstrip().startswith('REM'):
            listing.append('      ' + ind + '; ' + ln.lstrip()[3:].strip())
        else:
            extra = '' if numeric[n] == steps[n] else '    (%s)' % numeric[n].split(' ', 1)[1]
            listing.append('%4d  %s' % (n + 1, ind + steps[n] + extra))
            n += 1
    for d in ('programs', 'build', 'listings'):
        os.makedirs(os.path.join(ROOT, d), exist_ok=True)
    for d in ('programs', 'build'):
        with open(os.path.join(ROOT, d, NAME + '.txt'), 'w', encoding='utf-8') as fh:
            fh.write('\n'.join(numeric) + '\n')
    with open(os.path.join(ROOT, 'listings', NAME + '_doc.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(listing) + '\n')
    labels = B.labels_text(lines, num).replace('CHESS47 local labels: name (programs_rem/CHESS47.txt), number '
                                               '(build/CHESS47.txt)', 'MCHESS47 local labels: name (programs_rem/'
                                               'MCHESS47.txt), number (build/MCHESS47.txt)')
    with open(os.path.join(ROOT, 'listings', NAME + '_labels.txt'), 'w', encoding='utf-8') as fh:
        fh.write(labels)
    return numeric


if __name__ == '__main__':
    st = build()
    print('%s %5d steps, %2d local labels, about %d bytes (.p47, estimated); IF %d, DO %d' % (
        NAME, len(st), sum(1 for s in st if re.match(r'LBL \d\d', s)), B.estimate(st),
        sum(1 for s in st if s.startswith('IF ')), sum(1 for s in st if s.startswith('DO '))))
