# -*- coding: utf-8 -*-
"""SZIKRA 0.10 — mondat, nem szóhalom.

A felirat felül van. YOU után gépelés, ENTER-re egy mondat.
A 0 töröl. Nincs menetszám a képen.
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
zx = old.zx
ENTER, DELETE = 1, 2

WORDS = [
    "HI   ", "HELLO", "HELP ", "JUPIT", "MARS ", "MOON ", "STAR ",
    "SKY  ", "ORBIT", "CAR  ", "ROAD ", "FUEL ", "WHEEL",
]
# (másik szó, fajta) 0=IS IN 1=IS NEAR 2=USES 3=HAS 4=IS ON
LINKS = [
    [], [], [],
    [(7, 0), (4, 1)],
    [(7, 0), (3, 1)],
    [(7, 0)],
    [(7, 0)],
    [(6, 3), (5, 3)],
    [(7, 0)],
    [(10, 4), (11, 2)],
    [], [], [],
]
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
HINT = "0 DELETES  ENTER SENDS"
WLAB = "WORDS"
L1 = "HI HELLO HELP JUPIT MARS"
L2 = "MOON STAR SKY ORBIT"
L3 = "CAR ROAD FUEL WHEEL"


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


def zstr(text):
    return zx(text) + bytes([0xFF])


def bar():
    title = "SZIKRA 0.10"
    pad = 32 - len(title)
    left = pad // 2
    raw = (" " * left) + title + (" " * (pad - left))
    return bytes((b | 0x80) for b in zx(raw))


def build():
    a = old.Asm()
    nword = len(WORDS)

    def jp(name):
        a.imm(0xC3, name)

    a.lab("BOOT")
    a.imm(0x21, "TBAR")
    a.imm(0x11, "R0")
    a.b([0x06, 32])
    a.imm(0xCD, "PUTS")
    a.imm(0x21, "THINT")
    a.imm(0x11, "R1")
    a.b([0x06, len(HINT)])
    a.imm(0xCD, "PUTS")
    a.imm(0x21, "TWLAB")
    a.imm(0x11, "R7")
    a.b([0x06, len(WLAB)])
    a.imm(0xCD, "PUTS")
    a.imm(0x21, "TL1")
    a.imm(0x11, "R8")
    a.b([0x06, len(L1)])
    a.imm(0xCD, "PUTS")
    a.imm(0x21, "TL2")
    a.imm(0x11, "R9")
    a.b([0x06, len(L2)])
    a.imm(0xCD, "PUTS")
    a.imm(0x21, "TL3")
    a.imm(0x11, "R10")
    a.b([0x06, len(L3)])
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
    a.imm(0xCD, "SAY")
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
    a.imm(0x21, "TYOU")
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
    a.imm(0xCD, "CLRANS")
    a.imm(0x21, "TANS")
    a.imm(0x11, "RANS")
    a.b([0x06, 4])
    a.imm(0xCD, "PUTS")
    a.imm(0x21, "SNO")
    a.imm(0x11, "RANSC")
    a.imm(0xCD, "PSTR")
    a.imm(0x21, "SNO2")
    a.imm(0x11, "RANS2C")
    a.imm(0xCD, "PSTR")
    a.b([0xC9])

    a.lab("SAY")
    a.imm(0xCD, "CLRANS")
    a.imm(0x21, "TANS")
    a.imm(0x11, "RANS")
    a.b([0x06, 4])
    a.imm(0xCD, "PUTS")
    a.imm(0x3A, "START")
    a.b([0xFE, 3])
    a.rel(0x38, "GREET")
    a.b([0xFE, 10])
    a.rel(0x38, "DOFACT")
    a.b([0xFE, 13])
    a.rel(0x30, "DOFACT")
    a.b([0xFE, 10])
    a.rel(0x28, "SROAD")
    a.b([0xFE, 11])
    a.rel(0x28, "SFUEL")
    jp("SWHEEL")
    a.lab("GREET")
    a.b([0xFE, 2])
    a.rel(0x28, "SHELP")
    a.imm(0x21, "SHI")
    a.imm(0x11, "RANSC")
    a.imm(0xCD, "PSTR")
    a.imm(0x21, "SASK")
    a.imm(0x11, "RANS2C")
    a.imm(0xCD, "PSTR")
    a.b([0xC9])
    a.lab("SHELP")
    a.imm(0x21, "SHEL")
    a.imm(0x11, "RANSC")
    a.imm(0xCD, "PSTR")
    a.imm(0x21, "SHEL2")
    a.imm(0x11, "RANS2C")
    a.imm(0xCD, "PSTR")
    a.b([0xC9])
    a.lab("SROAD")
    a.imm(0x21, "SROA")
    a.imm(0x11, "RANSC")
    a.imm(0xCD, "PSTR")
    a.b([0xC9])
    a.lab("SFUEL")
    a.imm(0x21, "SFUE")
    a.imm(0x11, "RANSC")
    a.imm(0xCD, "PSTR")
    a.b([0xC9])
    a.lab("SWHEEL")
    a.imm(0x21, "SWHE")
    a.imm(0x11, "RANSC")
    a.imm(0xCD, "PSTR")
    a.b([0xC9])
    a.lab("DOFACT")
    a.b([0x06, 0x00])
    a.imm(0x11, "RANSC")
    a.imm(0xCD, "FACT")
    a.b([0x06, 0x01])
    a.imm(0x11, "RANS2C")
    a.imm(0xCD, "FACT")
    a.b([0xC9])

    a.lab("CLRANS")
    a.b([0xAF, 0x06, 32])
    a.imm(0x21, "RANS")
    a.imm(0xCD, "FILL")
    a.b([0xAF, 0x06, 32])
    a.imm(0x21, "RANS2")
    a.imm(0xCD, "FILL")
    a.b([0xC9])

    # B = 0 vagy 1, DE = képernyő
    a.lab("FACT")
    a.b([0xD5])
    a.imm(0x21, "LINKS")
    a.imm(0x3A, "START")
    a.b([0x87, 0x87, 0x5F, 0x16, 0x00, 0x19])
    a.b([0x78, 0x87, 0x5F, 0x16, 0x00, 0x19])
    a.b([0x7E, 0xFE, 0xFF])
    a.rel(0x28, "FEMP")
    a.b([0x4F, 0x23, 0x7E])
    a.imm(0x32, "KIND")
    a.b([0xD1, 0xC5])
    a.imm(0x3A, "START")
    a.imm(0xCD, "PWORD")
    a.imm(0xCD, "PHRASE")
    a.b([0xC1, 0x79])
    a.imm(0xCD, "PWORD")
    a.b([0xC9])
    a.lab("FEMP")
    a.b([0xD1, 0xC9])

    a.lab("PHRASE")
    a.imm(0x3A, "KIND")
    a.b([0xFE, 0])
    a.rel(0x28, "PH0")
    a.b([0xFE, 1])
    a.rel(0x28, "PH1")
    a.b([0xFE, 2])
    a.rel(0x28, "PH2")
    a.b([0xFE, 3])
    a.rel(0x28, "PH3")
    a.imm(0x21, "KON")
    jp("PSTR")
    a.lab("PH0")
    a.imm(0x21, "KIN")
    jp("PSTR")
    a.lab("PH1")
    a.imm(0x21, "KNEAR")
    jp("PSTR")
    a.lab("PH2")
    a.imm(0x21, "KUSE")
    jp("PSTR")
    a.lab("PH3")
    a.imm(0x21, "KHAS")
    jp("PSTR")

    a.lab("PSTR")
    a.b([0x7E, 0xFE, 0xFF])
    a.rel(0xC8, "PSTR") if False else a.b([0xC8])
    a.b([0x12, 0x23, 0x13])
    a.rel(0x18, "PSTR")

    a.lab("PWORD")
    a.b([0xD5])
    a.imm(0xCD, "WPTR")
    a.b([0xD1, 0x06, 0x05])
    a.lab("PW")
    a.b([0x7E, 0xFE, 0x00])
    a.rel(0xC8, "PW") if False else a.b([0xC8])
    a.b([0x12, 0x23, 0x13])
    a.rel(0x10, "PW")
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
    a.b([0x4F])
    a.imm(0x3A, "WLEN")
    a.b([0xB9])
    a.rel(0x38, "MNEXT")
    a.rel(0x28, "MNEXT")
    a.imm(0x3A, "BLEN")
    a.b([0x4F])
    a.imm(0x3A, "WLEN")
    a.b([0xB9])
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
    a.b([0x81])
    a.imm(0x21, "BLEN")
    a.b([0x46, 0xB8])
    a.rel(0x28, "MPOS")
    a.rel(0x38, "MPOS")
    a.rel(0x18, "MNEXT")
    a.lab("MNEXT")
    a.imm(0x21, "WIDX")
    a.b([0x34])
    a.imm(0x3A, "WIDX")
    a.b([0xFE, nword])
    a.rel(0x20, "MW")
    a.imm(0x3A, "FOUND")
    a.b([0xC9])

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
    a.b([0x1A, 0x4F, 0x7E, 0xB9])
    a.rel(0x20, "CNO")
    a.b([0x23, 0x13])
    a.rel(0x10, "CLOOP")
    a.b([0x3E, 0x00, 0xC9])
    a.lab("CNO")
    a.b([0x3E, 0x01, 0xC9])

    a.lab("FILL")
    a.b([0x77, 0x23])
    a.rel(0x10, "FILL")
    a.b([0xC9])

    a.lab("PUTS")
    a.b([0x7E, 0x12, 0x23, 0x13])
    a.rel(0x10, "PUTS")
    a.b([0xC9])

    a.lab("WPTR")
    a.imm(0x21, "WDATA")
    a.b([0xFE, 0x00])
    a.rel(0x28, "W0")
    a.b([0x47])
    a.lab("WM")
    a.b([0x11, 0x05, 0x00, 0x19])
    a.rel(0x10, "WM")
    a.lab("W0")
    a.b([0xC9])

    a.lab("TYOU")
    a.b(zx("YOU "))
    a.lab("TANS")
    a.b(zx("ANS "))
    a.lab("TBAR")
    a.b(bar())
    a.lab("THINT")
    a.b(zx(HINT))
    a.lab("TWLAB")
    a.b(zx(WLAB))
    a.lab("TL1")
    a.b(zx(L1))
    a.lab("TL2")
    a.b(zx(L2))
    a.lab("TL3")
    a.b(zx(L3))
    for name, text in (
        ("SHI", "HI. I AM SZIKRA"),
        ("SASK", "ASK ME A WORD"),
        ("SHEL", "I KNOW SOME WORDS"),
        ("SHEL2", "SEE THE LIST BELOW"),
        ("SNO", "I DONT KNOW THAT"),
        ("SNO2", "TRY MARS OR CAR"),
        ("SROA", "A CAR IS ON ROAD"),
        ("SFUE", "A CAR USES FUEL"),
        ("SWHE", "A CAR HAS WHEEL"),
        ("KIN", " IS IN "),
        ("KNEAR", " IS NEAR "),
        ("KUSE", " USES "),
        ("KHAS", " HAS "),
        ("KON", " IS ON "),
    ):
        a.lab(name)
        a.b(zstr(text))
    a.lab("WDATA")
    for w in WORDS:
        a.b(zx(w))
    a.lab("LINKS")
    for slots in LINKS:
        slots = list(slots) + [(0xFF, 0), (0xFF, 0)]
        for wid, kind in slots[:2]:
            a.b([wid & 0xFF, kind & 0xFF])
    for name in ("START", "LAST", "HELD", "FRESH", "BLEN", "FOUND", "BESTL", "WIDX", "WLEN", "POS", "KIND"):
        a.lab(name)
        a.b([0])
    a.lab("BUF")
    a.b([0] * 12)

    a.labels["R0"] = row(0)
    a.labels["R1"] = row(1)
    a.labels["RIN"] = row(2)
    a.labels["RINW"] = row(2, 4)
    a.labels["RANS"] = row(4)
    a.labels["RANSC"] = row(4, 4)
    a.labels["RANS2"] = row(5)
    a.labels["RANS2C"] = row(5, 4)
    a.labels["R7"] = row(7)
    a.labels["R8"] = row(8)
    a.labels["R9"] = row(9)
    a.labels["R10"] = row(10)
    return a.done(), a.labels


def ref_match(text):
    raw = zx(text)
    best_i, best_l = 0xFF, 0
    for i, w in enumerate(WORDS):
        sig = zx(w.rstrip())
        if len(sig) <= best_l or len(sig) > len(raw):
            continue
        for p in range(len(raw) - len(sig) + 1):
            if raw[p:p + len(sig)] == sig:
                best_i, best_l = i, len(sig)
                break
    return best_i


def unzx(data):
    out = []
    for b in data:
        b &= 0x7F
        if b == 0:
            out.append(" ")
        elif b == 0x1B:
            out.append(".")
        elif 0x1C <= b <= 0x25:
            out.append(chr(48 + b - 0x1C))
        elif 0x26 <= b <= 0x3F:
            out.append(chr(65 + b - 0x26))
        else:
            out.append("?")
    return "".join(out).rstrip()


def call_till(code, labels, addr, poke):
    sys.path.insert(0, "/tmp/move/oldrepo/eszkozok")
    import romsim
    z = romsim.Z80()
    z.mem[ORG:ORG + len(code)] = code
    poke(z.mem, labels)
    z.SP = 0x7DFE
    z.mem[0x7DFE] = 0
    z.mem[0x7DFF] = 0
    z.PC = addr
    for _ in range(300000):
        if z.PC == 0:
            return z
        z.step()
    raise SystemExit(f"beragadt PC={z.PC:04X}")


def motor():
    return bytes([0xC3, 0x00, 0x54])


def main():
    code, labels = build()
    if 0xBE in code:
        raise SystemExit("0xBE")
    if len(code) > 0x900:
        raise SystemExit(f"túl nagy {len(code)}")
    samples = ["MARS", "JUPIT", "HELLO", "HI", "HELP", "CAR", "XXCAR", "CARSTAR", "ZZZZ"]
    for text in samples:
        want = ref_match(text)
        raw = zx(text)

        def poke(mem, labels, raw=raw):
            mem[labels["BLEN"]] = len(raw)
            mem[labels["BUF"]:labels["BUF"] + len(raw)] = raw

        z = call_till(code, labels, labels["MATCH"], poke)
        if z.A != want:
            raise SystemExit(f"{text}: gép {z.A} várt {want}")

    def expect(word, line1, line2=""):
        def poke(mem, labels, word=word):
            mem[labels["START"]] = next(i for i, w in enumerate(WORDS) if w.rstrip() == word)

        z = call_till(code, labels, labels["SAY"], poke)
        a = unzx(z.mem[row(4):row(4) + 32])
        b = unzx(z.mem[row(5):row(5) + 32])
        if a != line1 or b != line2:
            raise SystemExit(f"{word}: {a!r} / {b!r} nem {line1!r} / {line2!r}")

    expect("MARS", "ANS MARS IS IN SKY", "    MARS IS NEAR JUPIT")
    expect("CAR", "ANS CAR IS ON ROAD", "    CAR USES FUEL")
    expect("HELLO", "ANS HI. I AM SZIKRA", "    ASK ME A WORD")
    expect("HELP", "ANS I KNOW SOME WORDS", "    SEE THE LIST BELOW")
    expect("ROAD", "ANS A CAR IS ON ROAD", "")
    expect("SKY", "ANS SKY HAS STAR", "    SKY HAS MOON")
    expect("MOON", "ANS MOON IS IN SKY", "")

    src = bytearray(open(os.path.join(KAZ, "szikra-by-GROK-0.9.p"), "rb").read())
    plain = bytearray(b ^ XOR for b in src[MOTOR_AT:MOTOR_AT + MOTOR_LEN])
    if plain[0] != 0x3A or plain[4] != 0x20:
        raise SystemExit("nem a motor eleje")
    tail = motor()
    plain[KEEP:] = tail + bytes(MOTOR_LEN - KEEP - len(tail))
    if plain[15:18] != bytes([0xC3, 0x00, 0x54]):
        raise SystemExit(plain[15:18].hex())
    enc = bytes(b ^ XOR for b in plain)
    if 0x80 in enc or 0xBE in plain:
        raise SystemExit("motor")
    src[MOTOR_AT:MOTOR_AT + MOTOR_LEN] = enc
    encd = bytes(b ^ XOR for b in code)
    if 0x80 in encd:
        raise SystemExit("szótár 0x80")
    src[DICT_AT:DICT_AT + len(code)] = encd
    if src.count(0x80) != 1 or src[-1] != 0x80:
        raise SystemExit("0x80")
    open(os.path.join(KAZ, "szikra-by-GROK-0.10.p"), "wb").write(src)
    name = bytes([0x38, 0x3F, 0x2E, 0x30, 0x37, 0x26 | 0x80])
    entry = bytearray(48)
    entry[0:6] = b"SZIKRA"
    size = str(len(src) + len(name)).encode()
    entry[32:32 + len(size)] = size
    open(os.path.join(KAZ, "szikra-by-GROK-0.10.t81"), "wb").write(
        b"EO81" + bytes(entry) + name + bytes(src)
    )
    print(f"ok {len(code)} bájt")


if __name__ == "__main__":
    main()
