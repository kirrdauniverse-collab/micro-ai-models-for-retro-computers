# -*- coding: utf-8 -*-
"""SZIKRA 0.9 — beírható szó.

Felül a név, alatta a gépelt sor. ENTER keres a szövegben, és két sorba írja
a kapcsolódó szavakat. A 0 töröl. SHIFT nyomva tartva ENTER kilenc menet.
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("szikra07", os.path.join(HERE, "szikra_07.py"))
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)

XOR = 0x3E
MOTOR_AT = 0x1F5
MOTOR_LEN = 160
KEEP = 15
DICT_AT = 0x295
ORG = 0x5400
KAZ = os.path.join(os.path.dirname(HERE), "kazettak")
WORDS = old.WORDS
zx = old.zx
ENTER, DELETE = 1, 2

ROWS = [
    (0xFE, [None, "Z", "X", "C", "V"]),
    (0xFD, list("ASDFG")),
    (0xFB, list("QWERT")),
    (0xF7, list("12345")),
    (0xEF, ["0", "9", "8", "7", "6"]),
    (0xDF, list("POIUY")),
    (0xBF, ["ENTER", "L", "K", "J", "H"]),
    (0x7F, [None, None, "M", "N", "B"]),
]
HINT1 = "JUPIT MARS SKY STAR"
HINT2 = "ORBIT CAR ROAD FUEL"


def row(n, col=0):
    return 0x4200 + n * 33 + col


def code_of(ch):
    if ch is None:
        return None
    if ch == "ENTER":
        return ENTER
    if ch == "0":
        return DELETE
    return zx(ch)[0]


def build():
    a = old.Asm()

    def jp(name):
        a.imm(0xC3, name)

    a.lab("BOOT")
    a.imm(0x21, "TH1")
    a.imm(0x11, "RH1")
    a.b([0x06, len(HINT1)])
    a.imm(0xCD, "PUTS")
    a.imm(0x21, "TH2")
    a.imm(0x11, "RH2")
    a.b([0x06, len(HINT2)])
    a.imm(0xCD, "PUTS")
    a.imm(0xCD, "DRAW")

    a.lab("MAIN")
    a.imm(0xCD, "SCAN")
    a.b([0xFE, 0x00])
    a.rel(0x20, "GOT")
    a.b([0xAF])
    a.imm(0x32, "LAST")
    jp("MAIN")
    a.lab("GOT")
    a.imm(0x21, "LAST")
    a.b([0x46, 0xB8])
    a.rel(0x28, "HELDK")
    a.imm(0x32, "LAST")
    a.b([0xFE, ENTER])
    a.rel(0x28, "SUBMIT")
    a.b([0xFE, DELETE])
    a.rel(0x28, "DEL")
    a.imm(0x32, "HELD")
    a.imm(0x3A, "FRESH")
    a.b([0xFE, 0x00])
    a.rel(0x28, "APP")
    a.b([0xAF])
    a.imm(0x32, "BLEN")
    a.imm(0x32, "FRESH")
    a.lab("APP")
    a.imm(0x3A, "BLEN")
    a.b([0xFE, 12])
    a.rel(0x38, "APP2")
    jp("MAIN")
    a.lab("APP2")
    a.imm(0x21, "BUF")
    a.imm(0x3A, "BLEN")
    a.b([0x5F, 0x16, 0x00, 0x19])
    a.imm(0x3A, "HELD")
    a.b([0x77])
    a.imm(0x21, "BLEN")
    a.b([0x34])
    jp("REDRAW")

    a.lab("HELDK")
    jp("MAIN")

    a.lab("DEL")
    a.imm(0x3A, "FRESH")
    a.b([0xFE, 0x01])
    a.rel(0x20, "DEL2")
    a.b([0xAF])
    a.imm(0x32, "BLEN")
    a.imm(0x32, "FRESH")
    jp("REDRAW")
    a.lab("DEL2")
    a.imm(0x3A, "BLEN")
    a.b([0xFE, 0x00])
    a.rel(0x28, "HELDK")
    a.imm(0x21, "BLEN")
    a.b([0x35])
    a.b([0xAF])
    a.imm(0x32, "FRESH")
    jp("REDRAW")

    a.lab("REDRAW")
    a.imm(0xCD, "DRAW")
    jp("MAIN")

    a.lab("SUBMIT")
    a.imm(0xCD, "MATCH")
    a.b([0xFE, 0xFF])
    a.rel(0x28, "UNK")
    a.imm(0x32, "START")
    a.b([0x01, 0xFE, 0xFE, 0xED, 0x78, 0xE6, 0x01])
    a.rel(0x20, "LOP")
    a.b([0x3E, 0x09])
    a.rel(0x18, "SETP")
    a.lab("LOP")
    a.b([0x3E, 0x03])
    a.lab("SETP")
    a.imm(0x32, "PASSES")
    a.imm(0xCD, "THINK")
    a.imm(0xCD, "SHOW")
    a.b([0x3E, 0x01])
    a.imm(0x32, "FRESH")
    jp("MAIN")
    a.lab("UNK")
    a.imm(0xCD, "NOWORD")
    a.b([0x3E, 0x01])
    a.imm(0x32, "FRESH")
    jp("MAIN")

    a.lab("SCAN")
    for port, chars in ROWS:
        a.b([0x01, 0xFE, port, 0xED, 0x78])
        for bit, ch in enumerate(chars):
            code = code_of(ch)
            if code is None:
                continue
            a.b([0xCB, 0x47 + 8 * bit, 0x20, 0x03, 0x3E, code, 0xC9])
    a.b([0xAF, 0xC9])

    a.lab("DRAW")
    a.b([0xAF, 0x06, 32])
    a.imm(0x21, "RIN")
    a.imm(0xCD, "FILL")
    a.imm(0x21, "TASK")
    a.imm(0x11, "RIN")
    a.b([0x06, 4])
    a.imm(0xCD, "PUTS")
    a.imm(0x3A, "BLEN")
    a.b([0xFE, 0x00])
    a.rel(0x28, "DRAW0")
    a.b([0x47])
    a.imm(0x21, "BUF")
    a.imm(0x11, "RINW")
    a.imm(0xCD, "PUTS")
    a.lab("DRAW0")
    a.b([0xC9])

    a.lab("NOWORD")
    a.b([0xAF, 0x06, 32])
    a.imm(0x21, "RANS")
    a.imm(0xCD, "FILL")
    a.b([0xAF, 0x06, 32])
    a.imm(0x21, "RANS2")
    a.imm(0xCD, "FILL")
    a.imm(0x21, "TNO")
    a.imm(0x11, "RANS")
    a.b([0x06, len("NO SUCH WORD")])
    a.imm(0xCD, "PUTS")
    a.b([0xC9])

    a.lab("SHOW")
    a.b([0xAF, 0x06, 32])
    a.imm(0x21, "RANS")
    a.imm(0xCD, "FILL")
    a.b([0xAF, 0x06, 32])
    a.imm(0x21, "RANS2")
    a.imm(0xCD, "FILL")
    a.imm(0x3A, "TOP")
    a.imm(0x11, "RANS")
    a.imm(0xCD, "COPYW")
    a.imm(0x21, "TNEAR")
    a.imm(0x11, "RANSN")
    a.b([0x06, 6])
    a.imm(0xCD, "PUTS")
    a.imm(0x21, "TOP")
    a.b([0x23, 0x7E])
    a.imm(0x11, "RANSB")
    a.imm(0xCD, "COPYW")
    a.imm(0x21, "TWITH")
    a.imm(0x11, "RANS2")
    a.b([0x06, 5])
    a.imm(0xCD, "PUTS")
    a.imm(0x21, "TOP")
    a.b([0x23, 0x23, 0x7E])
    a.imm(0x11, "RANS2W")
    a.imm(0xCD, "COPYW")
    a.imm(0x3A, "PASSES")
    a.b([0xFE, 9])
    a.rel(0x28, "SHI")
    a.imm(0x21, "TLO")
    a.rel(0x18, "SPUT")
    a.lab("SHI")
    a.imm(0x21, "THI")
    a.lab("SPUT")
    a.imm(0x11, "RANS2M")
    a.b([0x06, 4])
    a.imm(0xCD, "PUTS")
    a.b([0xC9])

    a.lab("MATCH")
    a.b([0x3E, 0xFF])
    a.imm(0x32, "FOUND")
    a.b([0xAF])
    a.imm(0x32, "BESTL")
    a.imm(0x32, "WIDX")
    a.lab("MW")
    a.imm(0x3A, "WIDX")
    a.imm(0xCD, "WPTR")
    a.b([0x06, 0x00])
    a.lab("MLEN")
    a.b([0x7E, 0xFE, 0x00])
    a.rel(0x28, "MLEND")
    a.b([0x04, 0x23, 0x78, 0xFE, 5])
    a.rel(0x20, "MLEN")
    a.lab("MLEND")
    a.b([0x78])
    a.imm(0x32, "WLEN")
    a.b([0xFE, 0x00])
    a.rel(0x28, "MNEXT")
    a.imm(0x3A, "BESTL")
    a.b([0x4F])                         # C = eddigi hossz
    a.imm(0x3A, "WLEN")
    a.b([0xB9])                         # CP C
    a.rel(0x38, "MNEXT")
    a.rel(0x28, "MNEXT")
    a.imm(0x3A, "BLEN")
    a.b([0x4F])
    a.imm(0x3A, "WLEN")
    a.b([0xB9])                         # A=wlen, C=blen
    a.rel(0x28, "MFIT")
    a.rel(0x38, "MFIT")
    a.rel(0x18, "MNEXT")
    a.lab("MFIT")
    a.b([0xAF])
    a.imm(0x32, "POS")
    a.lab("MPOS")
    a.imm(0xCD, "CMPW")
    a.b([0xFE, 0x00])
    a.rel(0x20, "MPOSN")
    a.imm(0x3A, "WIDX")
    a.imm(0x32, "FOUND")
    a.imm(0x3A, "WLEN")
    a.imm(0x32, "BESTL")
    a.rel(0x18, "MNEXT")
    a.lab("MPOSN")
    a.imm(0x21, "POS")
    a.b([0x34])
    a.imm(0x3A, "POS")
    a.b([0x4F])
    a.imm(0x3A, "WLEN")
    a.b([0x81])                         # ADD A,C  = pos+wlen
    a.imm(0x21, "BLEN")
    a.b([0x46, 0xB8])                   # LD B,(HL); CP B
    a.rel(0x28, "MPOS")
    a.rel(0x38, "MPOS")
    a.rel(0x18, "MNEXT")
    a.lab("MNEXT")
    a.imm(0x21, "WIDX")
    a.b([0x34])
    a.imm(0x3A, "WIDX")
    a.b([0xFE, 8])
    a.rel(0x20, "MW")
    a.imm(0x3A, "FOUND")
    a.b([0xC9])

    # CMPW: A=0 ha a POS-nál egyezik a WLEN betű
    a.lab("CMPW")
    a.imm(0x3A, "POS")
    a.imm(0x21, "BUF")
    a.b([0x5F, 0x16, 0x00, 0x19, 0xE5])
    a.imm(0x3A, "WIDX")
    a.imm(0xCD, "WPTR")
    a.b([0xD1])
    a.imm(0x3A, "WLEN")
    a.b([0x47])
    a.lab("CLOOP")
    a.b([0x1A, 0x4F, 0x7E, 0xB9])       # LD A,(DE); LD C,A; LD A,(HL); CP C
    a.rel(0x20, "CNO")
    a.b([0x23, 0x13])
    a.rel(0x10, "CLOOP")
    a.b([0x3E, 0x00, 0xC9])
    a.lab("CNO")
    a.b([0x3E, 0x01, 0xC9])

    a.lab("THINK")
    a.b([0xAF])
    a.imm(0x21, "SCORE")
    a.b([0x06, 0x08])
    a.lab("CLR")
    a.b([0x77, 0x23])
    a.rel(0x10, "CLR")
    a.imm(0x3A, "START")
    a.imm(0x21, "SCORE")
    a.b([0x5F, 0x16, 0x00, 0x19, 0x36, 0x01])
    a.imm(0x3A, "PASSES")
    a.b([0x47, 0xAF])
    a.imm(0x32, "PASS")
    a.lab("TLOOP")
    a.b([0xC5])
    a.imm(0xCD, "PICK")
    a.b([0xC1])
    a.imm(0x21, "PASS")
    a.b([0x34])
    a.rel(0x10, "TLOOP")
    a.imm(0xCD, "RANK")
    a.b([0xC9])

    a.lab("NEIPTR")
    a.imm(0x21, "NEI")
    a.b([0x87, 0x87, 0x87, 0x5F, 0x16, 0x00, 0x19, 0xC9])

    a.lab("PICK")
    a.imm(0x3A, "START")
    a.imm(0xCD, "NEIPTR")
    a.b([0xE5, 0x06, 0x04, 0x16, 0x00])
    a.lab("PCNT")
    a.b([0x23, 0x7E, 0x23, 0xFE, 0x00])
    a.rel(0x28, "PC1")
    a.b([0x14])
    a.lab("PC1")
    a.rel(0x10, "PCNT")
    a.b([0x7A, 0xFE, 0x00])
    a.rel(0x20, "PHAVE")
    a.b([0xE1, 0xC9])
    a.lab("PHAVE")
    a.imm(0x3A, "PASS")
    a.lab("PMOD")
    a.b([0xBA])
    a.rel(0x38, "POK")
    a.b([0x92])
    a.rel(0x18, "PMOD")
    a.lab("POK")
    a.b([0xE1, 0x87, 0x5F, 0x16, 0x00, 0x19, 0x4E, 0x23, 0x7E])
    a.imm(0x21, "SCORE")
    a.b([0x59, 0x16, 0x00, 0x19, 0x86, 0x77, 0xC9])

    a.lab("RANK")
    a.b([0x3E, 0x03])
    a.imm(0x32, "RLEFT")
    a.lab("R0")
    a.imm(0x21, "SCORE")
    a.b([0x06, 0x08, 0x16, 0x00, 0x1E, 0x00, 0x0E, 0x00])
    a.lab("R1")
    a.b([0x7E, 0xBA])
    a.rel(0x38, "R2")
    a.b([0x57, 0x59])
    a.lab("R2")
    a.b([0x23, 0x0C])
    a.rel(0x10, "R1")
    a.imm(0x3A, "RLEFT")
    a.b([0x47, 0x3E, 0x03, 0x90])
    a.imm(0x21, "TOP")
    a.b([0x85, 0x6F, 0x73, 0x7B])
    a.imm(0x21, "SCORE")
    a.b([0x5F, 0x16, 0x00, 0x19, 0x36, 0x00])
    a.imm(0x21, "RLEFT")
    a.b([0x35])
    a.rel(0x20, "R0")
    a.b([0xC9])

    a.lab("FILL")
    a.b([0x77, 0x23])
    a.rel(0x10, "FILL")
    a.b([0xC9])

    a.lab("PUTS")
    a.b([0x7E, 0x12, 0x23, 0x13])
    a.rel(0x10, "PUTS")
    a.b([0xC9])

    a.lab("COPYW")
    a.b([0xD5])
    a.imm(0xCD, "WPTR")
    a.b([0xD1, 0x06, 0x05])
    a.lab("CW")
    a.b([0x7E, 0x12, 0x23, 0x13])
    a.rel(0x10, "CW")
    a.b([0xC9])

    a.lab("WPTR")
    a.imm(0x21, "WORDS")
    a.b([0xFE, 0x00])
    a.rel(0x28, "W0")
    a.b([0x47])
    a.lab("WM")
    a.b([0x11, 0x05, 0x00, 0x19])
    a.rel(0x10, "WM")
    a.lab("W0")
    a.b([0xC9])

    a.lab("TASK")
    a.b(zx("ASK "))
    a.lab("TNO")
    a.b(zx("NO SUCH WORD"))
    a.lab("TLO")
    a.b(zx("LO 3"))
    a.lab("THI")
    a.b(zx("HI 9"))
    a.lab("TNEAR")
    a.b(zx(" NEAR "))
    a.lab("TWITH")
    a.b(zx("WITH "))
    a.lab("TH1")
    a.b(zx(HINT1))
    a.lab("TH2")
    a.b(zx(HINT2))
    a.lab("WORDS")
    for w in WORDS:
        a.b(zx(w))
    a.lab("NEI")
    for slots in old.NEI:
        for wid, weight in slots:
            a.b([wid, weight])
    for name, n in (
        ("START", 1), ("PASSES", 1), ("PASS", 1), ("RLEFT", 1),
        ("LAST", 1), ("HELD", 1), ("FRESH", 1), ("BLEN", 1),
        ("FOUND", 1), ("BESTL", 1), ("WIDX", 1), ("WLEN", 1), ("POS", 1),
    ):
        a.lab(name)
        a.b([0] * n)
    a.lab("SCORE")
    a.b([0] * 8)
    a.lab("TOP")
    a.b([0, 0, 0])
    a.lab("BUF")
    a.b([0] * 12)

    a.labels["RIN"] = row(3)
    a.labels["RINW"] = row(3, 4)
    a.labels["RANS"] = row(5)
    a.labels["RANSN"] = row(5, 5)
    a.labels["RANSB"] = row(5, 11)
    a.labels["RANS2"] = row(6)
    a.labels["RANS2W"] = row(6, 5)
    a.labels["RANS2M"] = row(6, 16)
    a.labels["RH1"] = row(18)
    a.labels["RH2"] = row(19)
    return a.done(), a.labels


def ref_match(text):
    raw = zx(text)
    best_i, best_l = 0xFF, 0
    for i, w in enumerate(WORDS):
        sig = zx(w.rstrip())
        if len(sig) <= best_l or len(sig) > len(raw):
            continue
        if sig in raw:
            # a bájtsorozat részsorozata
            for p in range(len(raw) - len(sig) + 1):
                if raw[p:p + len(sig)] == sig:
                    best_i, best_l = i, len(sig)
                    break
    return best_i


def call_till_ret(code, labels, addr, poke):
    sys.path.insert(0, "/tmp/move/oldrepo/eszkozok")
    import romsim
    z = romsim.Z80()
    z.mem[ORG:ORG + len(code)] = code
    poke(z.mem, labels)
    z.SP = 0x7E00
    z.mem[0x7DFE] = 0
    z.mem[0x7DFF] = 0
    z.SP = 0x7DFE
    z.PC = addr
    for _ in range(200000):
        if z.PC == 0:
            return z
        z.step()
    raise SystemExit(f"nem tért vissza {addr:04X} PC={z.PC:04X}")


def motor():
    base = 0x4600 + KEEP
    s1 = zx("SZIKRA 0.9") + b"\x00"
    s2 = zx("TYPE A WORD") + b"\x00"
    code = bytearray()
    labels = {}
    fix = []

    def lab(name):
        labels[name] = base + len(code)

    def raw(data):
        code.extend(data)

    def rel(op, name):
        fix.append((len(code) + 1, name, "r"))
        code.extend([op, 0])

    def imm(op, name):
        fix.append((len(code) + 1, name, "a"))
        code.extend([op, 0, 0])

    imm(0x21, "S1")
    raw([0x01, row(0) & 0xFF, row(0) >> 8])
    imm(0xCD, "PUTS")
    imm(0x21, "S2")
    raw([0x01, row(1) & 0xFF, row(1) >> 8])
    imm(0xCD, "PUTS")
    raw([0xC3, 0x00, 0x54])
    lab("PUTS")
    raw([0x7E, 0xFE, 0x00, 0xC8, 0x02, 0x03, 0x23])
    rel(0x18, "PUTS")
    lab("S1")
    raw(s1)
    lab("S2")
    raw(s2)
    for at, name, kind in fix:
        dest = labels[name]
        if kind == "r":
            relv = dest - (base + at + 1)
            if not -128 <= relv <= 127:
                raise SystemExit(name)
            code[at] = relv & 0xFF
        else:
            code[at] = dest & 0xFF
            code[at + 1] = dest >> 8
    if KEEP + len(code) > MOTOR_LEN:
        raise SystemExit(f"motor {KEEP + len(code)}")
    return bytes(code)


def main():
    code, labels = build()
    if 0xBE in code:
        raise SystemExit("0xBE a motorban")
    samples = ["MARS", "JUPIT", "SKY", "CAR", "XXCAR", "CARSTAR", "HELLO", "ORBIT"]
    for text in samples:
        want = ref_match(text)
        raw = zx(text)

        def poke(mem, labels, raw=raw):
            mem[labels["BLEN"]] = len(raw)
            mem[labels["BUF"]:labels["BUF"] + len(raw)] = raw

        z = call_till_ret(code, labels, labels["MATCH"], poke)
        if z.A != want:
            raise SystemExit(f"{text}: gép {z.A} várt {want}")
    for start, passes in ((0, 3), (5, 9)):
        want = old.ref_think(start, passes)[1]
        got = old.z80_think(code, labels, start, passes)[1]
        if got != want:
            raise SystemExit(f"think {start} {got} {want}")
    src = bytearray(open(os.path.join(KAZ, "szikra-by-GROK-0.8.p"), "rb").read())
    plain = bytearray(b ^ XOR for b in src[MOTOR_AT:MOTOR_AT + MOTOR_LEN])
    if plain[0] != 0x3A or plain[4] != 0x20:
        raise SystemExit("nem a motor eleje")
    tail = motor()
    plain[KEEP:] = tail + bytes(MOTOR_LEN - KEEP - len(tail))
    if plain[15] != 0x21 or plain[17] != 0x46:
        raise SystemExit(plain[15:20].hex())
    enc = bytes(b ^ XOR for b in plain)
    if 0x80 in enc or 0xBE in plain:
        raise SystemExit("motor kódolás")
    src[MOTOR_AT:MOTOR_AT + MOTOR_LEN] = enc
    encd = bytes(b ^ XOR for b in code)
    if 0x80 in encd:
        raise SystemExit("szótár 0x80")
    src[DICT_AT:DICT_AT + len(code)] = encd
    if src.count(0x80) != 1 or src[-1] != 0x80:
        raise SystemExit("0x80")
    open(os.path.join(KAZ, "szikra-by-GROK-0.9.p"), "wb").write(src)
    name = bytes([0x38, 0x3F, 0x2E, 0x30, 0x37, 0x26 | 0x80])
    entry = bytearray(48)
    entry[0:6] = b"SZIKRA"
    size = str(len(src) + len(name)).encode()
    entry[32:32 + len(size)] = size
    open(os.path.join(KAZ, "szikra-by-GROK-0.9.t81"), "wb").write(b"EO81" + bytes(entry) + name + bytes(src))
    print(f"ok {len(code)} bájt")
    for t in samples:
        print(t, WORDS[ref_match(t)].strip() if ref_match(t) != 0xFF else "nincs")


if __name__ == "__main__":
    main()
