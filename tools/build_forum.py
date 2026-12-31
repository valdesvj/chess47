#!/usr/bin/env python3
"""build_forum.py - the commented rejig source (.p47u) of CHESS47, for the forum and the PROGRAMS folder of a C47
release (as Almanac 47's and Zones 47's tools/build_forum.py: '@' header lines, then the steps).

  build/forum/CHESS47.p47u  from build/CHESS47.txt (the steps) and listings/CHESS47_doc.txt (the comments)

The steps are those of build/*.txt, one by one (the same .p47 as the plain listing): indented as the source
(STRUCT, two spaces a level), the partner numbers written (DO 01 ... ENDDO 01). After the '@' metadata, the
narrative of tools/forum/NAME.txt (what the program does and how to use it, in plain words), then the source's
header as technical notes. The source's comment blocks (its REM lines) are '@' lines before the steps they sit
before; the name of a label (LBL :INIT:) is given after ';' on its LBL and on each XEQ / GTO to it. rejig compiles
neither '@' lines nor what follows ';', so the comments take no memory. A line that starts with ';' or '#' would
become a REM step on the calculator (Almanac 47 DEVELOPMENT_NOTES): there are none.

  python3 tools/build_chess47.py   (writes it too)
  rejig: the .p47 of build/forum/CHESS47.p47u must be the size of the one of build/CHESS47.txt.
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'build', 'forum')
AUTHOR = 'Victor Valdes'
SOURCE = 'https://github.com/valdesvj/chess47'
COL = 32                              # the column of the ';' comments (wider steps: two spaces after them)

HEAD = {
    'CHESS47': """@ Index:   Chess against the calculator, with clocks and Chess960
@ Author:  %(author)s
@ Version: %(version)s
@ Source:  %(source)s
@ Tested:  played on Victor's C47 (v0.10); every version in the C47 simulator (python/c47sim.py):
@ Tested:  tests/test_chess47.py checks the moves, scores and choices of the search against python/chess47ref.py
@ Tested:  (the same algorithm, whose move generator gives the published perft counts), and matches against
@ Tested:  python-chess and Stockfish players (tools/match47.py, tools/elo47.py)
@ Input:   none: XEQ 'CHESS47', then the keys
@ Output:  the board; at 0 your stack and LASTx as before
@
""",
}

STEP = re.compile(r'^\s*(\d+)  (.*)$')
NAMED = re.compile(r'^(\s*)(.*?)\s{4}\((\d+)\)$')            # "XEQ :INIT:    (83)", "DO    (01)"


# The forum file goes to the firmware repository (c43 res/PROGRAMS), whose AGENTS.md refuses history in comments: the
# source's version notes are left out there (they stay in programs_rem/ and DEVELOPMENT_NOTES.md). Exact rewrites
# first (the sentences that tell what changed), then the version labels.
HISTORY_EDITS = (
    ('so BD (14 x 120) became BB the board', 'so the board is BB'),
    (' (v0.6.0: 62 000 + 9 600)', ''),
    ('0 level 2 as before v0.10.2; then its move tested', "0 level 2's plain search; then its move tested"),
    ('level 2 (v0.10.2; (CST, 19) not 0:', 'level 2 ((CST, 19) not 0:'),
    ('Not when the reply takes a king (v0.7.1: the', 'Not when the reply takes a king (the'),
    ("taking king's 20 000 cancelled the king's loss, so a king move next to the other king looked legal)",
     "taking king's 20 000 would cancel the king's loss, and a king move next to the other king would look legal)"),
    ("; v0.10.2's mate test made it about 45 % longer", ''),
    ("so v0.10.0's 1 - SIGN |R98 - X| was 0 for every key", 'so 1 - SIGN |R98 - X| would be 0 for every key'),
    ('(the arrows did nothing) ----', '(the arrows would do nothing) ----'),
)
VERSION = r'v\d+\.\d+\.\d+'
HISTORY_RULES = (
    (re.compile(r'^(\s*)' + VERSION + r': (\w)'), lambda m: m.group(1) + m.group(2).upper()),  # "v0.12.1: only ..." -> "Only ..."
    (re.compile(r'\(' + VERSION + r': '), '('),                        # "(v0.10.0: move now ...)"
    (re.compile(r' ?\(' + VERSION + r'\)'), ''),                       # "(v0.8.1)"
    (re.compile(r' since ' + VERSION), ''),                            # "as the panel since v0.6.0"
)
# what may still name a version: the version line, the test record, LOCT47's own version, and the saved games of
# older versions the program reads
HISTORY_KEPT = ('CHESS47 v', '@ Tested:', 'LOCT47 v', 'A record of v0.6.0', 'a game of v0.9.0 or before')


def no_history(text):
    """A comment line of the forum file without the source's version history (HISTORY_EDITS, HISTORY_RULES)."""
    for a, b in HISTORY_EDITS:
        text = text.replace(a, b)
    for rx, b in HISTORY_RULES:
        text = rx.sub(b, text)
    return text


def narrative(name):
    """tools/forum/NAME.txt: what the program does and how to use it, in plain words, as '@' lines."""
    fn = os.path.join(ROOT, 'tools', 'forum', name + '.txt')
    lines = open(fn, encoding='utf-8').read().rstrip('\n').split('\n')
    return ['@ ' + ln if ln.strip() else '@' for ln in lines] + ['@']


def parse(name):
    """The doc listing: the header comments, then [(indent, step text with names, number, comments before it)]."""
    head, steps, pending = [], [], []
    for ln in open(os.path.join(ROOT, 'listings', name + '_doc.txt'), encoding='utf-8'):
        ln = ln.rstrip('\n')
        m = STEP.match(ln)
        if m:
            body = m.group(2)
            ind = body[:len(body) - len(body.lstrip())]
            steps.append((ind, body.strip(), int(m.group(1)), pending)); pending = []
        elif ln.strip().startswith(';'):
            text = ln.strip()[1:].strip()
            (pending if steps else head).append(text)          # before step 1: the program's header
    return head, steps


def data_notes(name, plain, names):
    """Notes on numbered labels with no name (none in CHESS47; kept from Logic 47)."""
    return {}


def build(name):
    head, steps = parse(name)
    plain = open(os.path.join(ROOT, 'build', name + '.txt'), encoding='utf-8').read().split('\n')
    plain = [s for s in plain if s.strip()]
    if len(plain) != len(steps):
        raise SystemExit('%s: %d steps in build/, %d in listings/' % (name, len(plain), len(steps)))
    m = re.search(r'v(\d+\.\d+\.\d+)', head[0])
    version = m.group(1) if m else '?'
    names = {}                                                    # label number -> :NAME:
    for ind, text, n, com in steps:
        mm = NAMED.match(ind + text)
        if mm and mm.group(2).startswith('LBL :'):
            names[mm.group(3)] = mm.group(2)[4:]
    out = [(HEAD[name] % dict(author=AUTHOR, version=version, source=SOURCE)).rstrip('\n')]
    data = data_notes(name, plain, names)
    out += narrative(name)
    out += ['@ ---- Technical notes (from the commented source) ----']
    out += ['@ ' + no_history(h) if h else '@' for h in head] + ['@', '']
    for k, ((ind, text, n, com), step) in enumerate(zip(steps, plain)):
        if ';' in step or step.lstrip().startswith(('#', '@')):
            raise SystemExit('%s step %d: %r would not survive rejig' % (name, n, step))
        if com:                                                  # the source's comment block: '@' lines (not compiled)
            if com[0].startswith('----') and out[-1] != '':
                out.append('@')
            out += ['@ ' + no_history(ind + c) if c else '@' for c in com]
        note = ''
        mm = re.fullmatch(r'(LBL|XEQ|GTO) (\d\d)', step)
        if mm and mm.group(2) in names:
            note = names[mm.group(2)] if mm.group(1) == 'LBL' else '-> ' + names[mm.group(2)]
        mc = re.fullmatch(r'@([A-Z]+)\s{4}\(\d+\)', text)
        if mc:                                                   # a constant of the source: its name
            note = 'row ' + mc.group(1) if mc.group(1) != 'BD' else 'rows of BD'
        if k in data:
            note = (note + '  ' if note else '') + data[k]
        line = ind + step
        if note:
            line = line.ljust(COL) + '; ' + note if len(line) < COL else line + '  ; ' + note
        out.append(line)
    os.makedirs(OUT, exist_ok=True)
    fn = os.path.join(OUT, name + '.p47u')
    with open(fn, 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(out).rstrip('\n') + '\n')
    ncom = sum(1 for ln in out if ln.startswith('@ ') or re.search(r'\s; ', ln))
    print('build/forum/%s.p47u  %d steps, %d with a comment, version %s' % (name, len(plain), ncom, version))
    return out


if __name__ == '__main__':
    for nm in sys.argv[1:] or ('CHESS47',):
        build(nm)
