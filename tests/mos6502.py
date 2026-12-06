"""mos6502.py - a small 6502 assembler and emulator, enough to run Peter Jennings' MicroChess (docs/microchess/
Microchess6502.txt, the KIM-1 source as published at benlo.com) as it is, the referee of python/mchess47ref.py.

  asm(text)             -> (code, mem, sym): code[address] = (mnemonic, mode, operand, size); mem the data bytes
                           (db, asc); sym the labels and equates (upper case)
  CPU(code, mem, sym)   run(start, stop=(addresses...)) from start until PC reaches one of stop, or an RTS
                        empties the call made by run (a sentinel return address)

The source's syntax (TASS-like): labels at column 0, `NAME = value` equates, `*=` the origin, db, asc, ';' comments;
operands #imm, zp / abs, zp,X / abs,X, abs,Y (a zero page address with ,Y is assembled absolute, as there is no
LDA zp,Y), relative branches. Binary arithmetic only (the program starts with CLD). Zero page indexed addresses wrap
in page 0 (MicroChess relies on it: BCAP0,X with X = $FF..$FC is WCAP1, BCAP1, WCAP2, BCAP2)."""
import re

BRANCH = {'BCC', 'BCS', 'BEQ', 'BNE', 'BMI', 'BPL', 'BVC', 'BVS'}
IMPLIED = {'TAX', 'TAY', 'TXA', 'TYA', 'TSX', 'TXS', 'PHA', 'PLA', 'PHP', 'PLP', 'INX', 'INY', 'DEX', 'DEY',
           'CLC', 'SEC', 'CLV', 'CLD', 'SED', 'RTS', 'NOP', 'PHY', 'PLY', 'PHX', 'PLX'}
ZPY = {'LDX', 'STX'}                       # the only instructions with a zero page,Y mode


def _num(tok, sym):
    tok = tok.strip()
    if tok.startswith('"') and tok.endswith('"') and len(tok) == 3:
        return ord(tok[1])
    total = 0
    for sign, part in re.findall(r'([+-]?)\s*([^+-]+)', tok):
        part = part.strip()
        if part.startswith('$'):
            v = int(part[1:], 16)
        elif part.isdigit():
            v = int(part)
        else:
            v = sym.get(part.upper())
            if v is None:
                return None
        total += -v if sign == '-' else v
    return total


def _split(line):
    """label, mnemonic, operand of a source line (comments off; strings kept)."""
    out, q = '', False
    for ch in line:
        if ch == '"':
            q = not q
        if ch == ';' and not q:
            break
        out += ch
    if not out.strip():
        return None, None, None
    label = None
    if out[0] not in ' \t':
        parts = out.split(None, 1)
        label, out = parts[0], (parts[1] if len(parts) > 1 else '')
    parts = out.strip().split(None, 1)
    if not parts:
        return label, None, None
    return label, parts[0], (parts[1].strip() if len(parts) > 1 else '')


def asm(text):
    lines = text.split('\n')
    sym = {}
    for _pass in (1, 2):
        pc, code, mem = 0, {}, {}
        for ln in lines:
            label, mn, opd = _split(ln)
            if label and mn == '=':
                sym[label.upper()] = _num(opd, sym)
                continue
            if label and label.startswith('*='):
                pc = _num(label[2:], sym)
                continue
            if mn and mn.startswith('*='):
                pc = _num(mn[2:] + (opd or ''), sym)
                continue
            if label:
                sym[label.upper()] = pc
            if not mn:
                continue
            m = mn.upper()
            if m in ('CPU', 'PAGE'):
                continue
            if m == 'DB':
                for t in opd.split(','):
                    mem[pc] = (_num(t, sym) or 0) & 0xFF
                    pc += 1
                continue
            if m == 'ASC':
                s = opd.strip()[1:-1]
                for ch in s:
                    mem[pc] = ord(ch)
                    pc += 1
                continue
            if m in IMPLIED:
                code[pc] = (m, 'imp', None, 1)
                pc += 1
                continue
            if m in ('ASL', 'LSR', 'ROL', 'ROR') and not opd:
                code[pc] = (m, 'acc', None, 1)
                pc += 1
                continue
            if m in BRANCH:
                code[pc] = (m, 'rel', _num(opd, sym), 2)
                pc += 2
                continue
            if m in ('JSR', 'JMP'):
                code[pc] = (m, 'abs', _num(opd, sym), 3)
                pc += 3
                continue
            if opd.startswith('#'):
                v = _num(opd[1:], sym)
                code[pc] = (m, 'imm', None if v is None else v & 0xFF, 2)
                pc += 2
                continue
            idx = None
            if ',' in opd:
                opd, idx = [t.strip() for t in opd.rsplit(',', 1)]
                idx = idx.upper()
            v = _num(opd, sym)
            zp = v is not None and v < 0x100 and (idx != 'Y' or m in ZPY)
            mode = ('zp' if zp else 'abs') + ({'X': 'x', 'Y': 'y'}[idx] if idx else '')
            size = 2 if zp else 3
            code[pc] = (m, mode, v, size)
            pc += size
    return code, mem, sym


class CPU:
    def __init__(self, code, mem, sym):
        self.code, self.sym = code, sym
        self.m = bytearray(0x10000)
        for a, v in mem.items():
            self.m[a] = v
        self.a = self.x = self.y = 0
        self.s = 0xFF
        self.n = self.z = self.c = self.v = 0
        self.steps = 0

    def push(self, v):
        self.m[0x100 + self.s] = v & 0xFF
        self.s = (self.s - 1) & 0xFF

    def pull(self):
        self.s = (self.s + 1) & 0xFF
        return self.m[0x100 + self.s]

    def nz(self, v):
        v &= 0xFF
        self.n, self.z = v >> 7, int(v == 0)
        return v

    def addr(self, mode, op):
        if mode == 'zp':
            return op
        if mode == 'zpx':
            return (op + self.x) & 0xFF
        if mode == 'zpy':
            return (op + self.y) & 0xFF
        if mode == 'abs':
            return op
        if mode == 'absx':
            return (op + self.x) & 0xFFFF
        if mode == 'absy':
            return (op + self.y) & 0xFFFF
        raise ValueError(mode)

    def flags(self):
        return self.n << 7 | self.v << 6 | 0x30 | self.z << 1 | self.c

    def setflags(self, p):
        self.n, self.v, self.z, self.c = p >> 7 & 1, p >> 6 & 1, p >> 1 & 1, p & 1

    def adc(self, v):
        r = self.a + v + self.c
        self.v = int(((self.a ^ r) & (v ^ r) & 0x80) != 0)
        self.c = int(r > 0xFF)
        self.a = self.nz(r)

    def run(self, start, stop=(), maxsteps=10 ** 9, hook=None):
        """From start (as a JSR: a sentinel return address) until PC is in stop or the call returns. Returns PC."""
        self.push(0xFF)
        self.push(0xFE)                                    # RTS returns to $FFFF: the sentinel
        pc = start
        while True:
            if pc == 0xFFFF or pc in stop:
                return pc
            if hook:
                hook(self, pc)
            mn, mode, op, size = self.code[pc]
            self.steps += 1
            if self.steps > maxsteps:
                raise RuntimeError('too many steps')
            nxt = pc + size
            if mode == 'imm':
                val = op
            elif mode in ('imp', 'acc', 'rel') or mn in ('JSR', 'JMP') or mn.startswith('ST'):
                val = None
            else:
                val = self.m[self.addr(mode, op)]
            if mn == 'LDA':
                self.a = self.nz(val)
            elif mn == 'LDX':
                self.x = self.nz(val)
            elif mn == 'LDY':
                self.y = self.nz(val)
            elif mn == 'STA':
                self.m[self.addr(mode, op)] = self.a
            elif mn == 'STX':
                self.m[self.addr(mode, op)] = self.x
            elif mn == 'STY':
                self.m[self.addr(mode, op)] = self.y
            elif mn == 'TAX':
                self.x = self.nz(self.a)
            elif mn == 'TAY':
                self.y = self.nz(self.a)
            elif mn == 'TXA':
                self.a = self.nz(self.x)
            elif mn == 'TYA':
                self.a = self.nz(self.y)
            elif mn == 'TSX':
                self.x = self.nz(self.s)
            elif mn == 'TXS':
                self.s = self.x
            elif mn == 'PHA':
                self.push(self.a)
            elif mn == 'PLA':
                self.a = self.nz(self.pull())
            elif mn == 'PHP':
                self.push(self.flags())
            elif mn == 'PLP':
                self.setflags(self.pull())
            elif mn == 'INX':
                self.x = self.nz(self.x + 1)
            elif mn == 'INY':
                self.y = self.nz(self.y + 1)
            elif mn == 'DEX':
                self.x = self.nz(self.x - 1)
            elif mn == 'DEY':
                self.y = self.nz(self.y - 1)
            elif mn in ('INC', 'DEC'):
                a = self.addr(mode, op)
                self.m[a] = self.nz(self.m[a] + (1 if mn == 'INC' else -1))
            elif mn == 'CLC':
                self.c = 0
            elif mn == 'SEC':
                self.c = 1
            elif mn == 'CLV':
                self.v = 0
            elif mn in ('CLD', 'NOP'):
                pass
            elif mn == 'ADC':
                self.adc(val)
            elif mn == 'SBC':
                self.adc(val ^ 0xFF)
            elif mn in ('CMP', 'CPX', 'CPY'):
                r = {'CMP': self.a, 'CPX': self.x, 'CPY': self.y}[mn] - val
                self.c = int(r >= 0)
                self.nz(r)
            elif mn == 'AND':
                self.a = self.nz(self.a & val)
            elif mn == 'ORA':
                self.a = self.nz(self.a | val)
            elif mn in ('ASL', 'LSR', 'ROL'):
                v = self.a if mode == 'acc' else self.m[self.addr(mode, op)]
                if mn == 'ASL':
                    self.c, r = v >> 7, v << 1
                elif mn == 'LSR':
                    self.c, r = v & 1, v >> 1
                else:
                    r = v << 1 | self.c
                    self.c = v >> 7
                r = self.nz(r)
                if mode == 'acc':
                    self.a = r
                else:
                    self.m[self.addr(mode, op)] = r
            elif mn in BRANCH:
                take = {'BCC': not self.c, 'BCS': self.c, 'BEQ': self.z, 'BNE': not self.z, 'BMI': self.n,
                        'BPL': not self.n, 'BVC': not self.v, 'BVS': self.v}[mn]
                if take:
                    nxt = op
            elif mn == 'JSR':
                ret = pc + 2
                self.push(ret >> 8)
                self.push(ret)
                nxt = op
            elif mn == 'JMP':
                nxt = op
            elif mn == 'RTS':
                lo = self.pull()
                nxt = (self.pull() << 8 | lo) + 1
            else:
                raise ValueError('not emulated: %s at %04X' % (mn, pc))
            pc = nxt & 0xFFFF if nxt != 0x10000 else 0xFFFF
