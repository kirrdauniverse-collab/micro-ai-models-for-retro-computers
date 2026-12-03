# -*- coding: utf-8 -*-
"""SZIKRA 0.7 — szavak és kapcsolatok a 0x5400-on.

Az 1–8 gomb egy szót választ. Sima nyomás: 3 menet. SHIFT-tel: 9 menet.
Minden menet a következő legerősebb szomszédot számolja, ezért a kilenc
menet nem ugyanaz a rendezés kilencszer. A győztesekből egy rövid sor áll.
A ROM betűképe nincs használva.
"""
import os
import sys

XOR = 0x3E
MOTOR_AT = 0x1F5
MOTOR_LEN = 160
KEEP = 15          # a három CALL után; a 17 a régi LD HL két bájtját is bent hagyta
DICT_AT = 0x295
ORG = 0x5400
HERE = os.path.dirname(os.path.abspath(__file__))
KAZ = os.path.join(os.path.dirname(HERE), "kazettak")

WORDS = ["JUPIT", "MARS ", "SKY  ", "STAR ", "ORBIT", "CAR  ", "ROAD ", "FUEL "]
NEI = [
    [(2, 8), (3, 7), (1, 6), (4, 6)],
    [(2, 7), (0, 6), (3, 6), (4, 4)],
    [(0, 8), (3, 8), (1, 7), (4, 3)],
    [(2, 8), (0, 7), (1, 6), (4, 4)],
    [(0, 6), (1, 4), (3, 4), (2, 3)],
    [(6, 8), (7, 6), (0, 0), (0, 0)],
    [(5, 8), (7, 5), (0, 0), (0, 0)],
    [(5, 6), (6, 5), (0, 0), (0, 0)],
]


def zx(text):
    out = []
    for ch in text:
        if ch == " ":
            out.append(0)
        elif ch == ".":
            out.append(0x1B)
        elif "0" <= ch <= "9":
            out.append(0x1C + ord(ch) - 48)
        elif "A" <= ch <= "Z":
            out.append(0x26 + ord(ch) - 65)
        else:
            raise SystemExit(ch)
    return bytes(out)


class Asm:
    def __init__(self):
        self.code = bytearray()
        self.fix = []
        self.labels = {}

    def lab(self, name):
        self.labels[name] = ORG + len(self.code)

    def b(self, data):
        self.code += bytes(data)

    def rel(self, op, name):
        self.fix.append((len(self.code) + 1, name, "r"))
        self.b([op, 0])

    def imm(self, op, name):
        self.fix.append((len(self.code) + 1, name, "a"))
        self.b([op, 0, 0])

    def done(self):
        for at, name, kind in self.fix:
            dest = self.labels[name]
            if kind == "r":
                rel = dest - (ORG + at + 1)
                if not -128 <= rel <= 127:
                    raise SystemExit(name)
                self.code[at] = rel & 0xFF
            else:
                self.code[at] = dest & 0xFF
                self.code[at + 1] = dest >> 8
        return bytes(self.code)


def build():
    a = Asm()
    a.lab("MAIN")
    a.imm(0xCD, "KEY")
    a.b([0xFE, 0xFF])
    a.rel(0x28, "MAIN")
    a.imm(0x32, "START")
    a.b([0x79])
    a.imm(0x32, "PASSES")
    a.imm(0xCD, "WAITUP")
    a.imm(0xCD, "THINK")
    a.imm(0xCD, "SHOW")
    a.rel(0x18, "MAIN")

    a.lab("KEY")
    a.b([0x01, 0xFE, 0xFE, 0xED, 0x78, 0xE6, 0x01, 0x0E, 0x03, 0x20, 0x02, 0x0E, 0x09])
    a.b([0x01, 0xFE, 0xF7, 0xED, 0x78, 0xE6, 0x1F, 0xFE, 0x1F])
    a.rel(0x28, "K678")
    a.b([0x5F, 0x06, 0x00])             # LD E,A; LD B,0
    a.lab("KBIT")
    a.b([0x7B, 0x1F, 0x5F])             # LD A,E; RRA; LD E,A
    a.rel(0x30, "KHIT")
    a.b([0x04, 0x78, 0xFE, 0x05])
    a.rel(0x20, "KBIT")
    a.rel(0x18, "KNONE")
    a.lab("KHIT")
    a.b([0x78, 0xC9])
    a.lab("K678")
    a.b([0x01, 0xFE, 0xEF, 0xED, 0x78, 0xCB, 0x67])
    a.rel(0x28, "K6")                   # BIT 4 = 0 → 6-os
    a.b([0xCB, 0x5F])
    a.rel(0x28, "K7")
    a.b([0xCB, 0x57])
    a.rel(0x28, "K8")
    a.lab("KNONE")
    a.b([0x3E, 0xFF, 0xC9])
    a.lab("K6")
    a.b([0x3E, 0x05, 0xC9])
    a.lab("K7")
    a.b([0x3E, 0x06, 0xC9])
    a.lab("K8")
    a.b([0x3E, 0x07, 0xC9])

    a.lab("WAITUP")
    a.b([0x01, 0xFE, 0xF7, 0xED, 0x78, 0xE6, 0x1F, 0xFE, 0x1F])
    a.rel(0x20, "WAITUP")
    a.b([0x01, 0xFE, 0xEF, 0xED, 0x78, 0xE6, 0x1C, 0xFE, 0x1C])
    a.rel(0x20, "WAITUP")
    a.b([0xC9])

    a.lab("THINK")
    a.b([0xAF])
    a.imm(0x21, "SCORE")
    a.b([0x06, 0x08])
    a.lab("CLR")
    a.b([0x77, 0x23])
    a.rel(0x10, "CLR")                  # DJNZ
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
    a.b([0x34])                         # INC (HL)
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
    a.b([0x23, 0x7E, 0x23, 0xB7])
    a.rel(0x28, "PC1")
    a.b([0x14])                         # INC D
    a.lab("PC1")
    a.rel(0x10, "PCNT")
    a.b([0x7A, 0xB7])
    a.rel(0x20, "PHAVE")
    a.b([0xE1, 0xC9])
    a.lab("PHAVE")
    a.imm(0x3A, "PASS")
    a.lab("PMOD")
    a.b([0xBA])                         # CP D
    a.rel(0x38, "POK")                  # JR C
    a.b([0x92])                         # SUB D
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
    a.b([0x7E, 0xBA])                   # LD A,(HL); CP D
    a.rel(0x38, "R2")
    a.b([0x57, 0x59])                   # LD D,A; LD E,C
    a.lab("R2")
    a.b([0x23, 0x0C])
    a.rel(0x10, "R1")
    a.imm(0x3A, "RLEFT")
    a.b([0x47, 0x3E, 0x03, 0x90])       # LD B,A; LD A,3; SUB B
    a.imm(0x21, "TOP")
    a.b([0x85, 0x6F, 0x73])             # ADD A,L; LD L,A; LD (HL),E
    a.b([0x7B])                         # LD A,E  a nyertes sorszáma
    a.imm(0x21, "SCORE")
    a.b([0x5F, 0x16, 0x00, 0x19, 0x36, 0x00])
    a.imm(0x21, "RLEFT")
    a.b([0x35])
    a.rel(0x20, "R0")
    a.b([0xC9])

    a.lab("SHOW")
    a.b([0xAF])
    a.imm(0x21, "ROW12")
    a.b([0x06, 0x20])
    a.imm(0xCD, "FILL")
    a.b([0xAF])
    a.imm(0x21, "ROW14")
    a.b([0x06, 0x20])
    a.imm(0xCD, "FILL")
    a.b([0xAF])
    a.imm(0x21, "ROW16")
    a.b([0x06, 0x20])
    a.imm(0xCD, "FILL")
    a.imm(0x3A, "PASSES")
    a.b([0xFE, 0x09])
    a.rel(0x28, "SHI")
    a.imm(0x21, "TLO")
    a.rel(0x18, "SMSG")
    a.lab("SHI")
    a.imm(0x21, "THI")
    a.lab("SMSG")
    a.imm(0x11, "ROW12")
    a.b([0x06, 0x04])
    a.imm(0xCD, "PUTS")
    a.imm(0x3A, "START")
    a.imm(0x11, "ROW12W")
    a.imm(0xCD, "COPYW")
    a.imm(0x3A, "TOP")
    a.imm(0x11, "ROW14")
    a.imm(0xCD, "COPYW")
    a.imm(0x21, "TNEAR")
    a.imm(0x11, "ROW14N")
    a.b([0x06, 0x06])
    a.imm(0xCD, "PUTS")
    a.imm(0x21, "TOP")
    a.b([0x23, 0x7E])
    a.imm(0x11, "ROW14B")
    a.imm(0xCD, "COPYW")
    a.imm(0x21, "TWITH")
    a.imm(0x11, "ROW16")
    a.b([0x06, 0x05])
    a.imm(0xCD, "PUTS")
    a.imm(0x21, "TOP")
    a.b([0x23, 0x23, 0x7E])
    a.imm(0x11, "ROW16W")
    a.imm(0xCD, "COPYW")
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
    a.b([0xB7])
    a.rel(0x28, "W0")
    a.b([0x47])
    a.lab("WM")
    a.b([0x11, 0x05, 0x00, 0x19])
    a.rel(0x10, "WM")
    a.lab("W0")
    a.b([0xC9])

    # adat
    a.lab("TLO")
    a.b(zx("LO 3"))
    a.lab("THI")
    a.b(zx("HI 9"))
    a.lab("TNEAR")
    a.b(zx(" NEAR "))
    a.lab("TWITH")
    a.b(zx("WITH "))
    a.lab("WORDS")
    for w in WORDS:
        a.b(zx(w))
    a.lab("NEI")
    for slots in NEI:
        for wid, weight in slots:
            a.b([wid, weight])
    a.lab("START")
    a.b([0])
    a.lab("PASSES")
    a.b([3])
    a.lab("PASS")
    a.b([0])
    a.lab("RLEFT")
    a.b([0])
    a.lab("SCORE")
    a.b([0] * 8)
    a.lab("TOP")
    a.b([0, 0, 0])
    # képernyőcímek, nem bájtok
    a.labels["ROW12"] = 0x4200 + 12 * 33
    a.labels["ROW12W"] = 0x4200 + 12 * 33 + 6
    a.labels["ROW14"] = 0x4200 + 14 * 33
    a.labels["ROW14N"] = 0x4200 + 14 * 33 + 5
    a.labels["ROW14B"] = 0x4200 + 14 * 33 + 11
    a.labels["ROW16"] = 0x4200 + 16 * 33
    a.labels["ROW16W"] = 0x4200 + 16 * 33 + 5
    code = a.done()
    return code, a.labels


def ref_think(start, passes):
    score = [0] * 8
    score[start] = 1
    slots = [(wid, weight) for wid, weight in NEI[start] if weight]
    for p in range(passes):
        wid, weight = slots[p % len(slots)]
        score[wid] += weight
    top = []
    work = score[:]
    for _ in range(3):
        best = max(range(8), key=lambda i: (work[i], i))
        top.append(best)
        work[best] = -1
    return score, top


def z80_think(code, labels, start, passes):
    sys.path.insert(0, "/tmp/move/oldrepo/eszkozok")
    import romsim
    z = romsim.Z80()
    z.mem[ORG:ORG + len(code)] = code
    z.mem[labels["START"]] = start
    z.mem[labels["PASSES"]] = passes
    z.SP = 0x7E80
    z.mem[z.SP - 2] = 0x00
    z.mem[z.SP - 1] = 0x00
    z.SP -= 2
    z.PC = labels["THINK"]
    for _ in range(200000):
        if z.PC == 0:
            break
        z.step()
    else:
        raise SystemExit(f"THINK nem tért vissza, PC={z.PC:04X}")
    score = list(z.mem[labels["SCORE"]:labels["SCORE"] + 8])
    # RANK kinullázza a pontozást, a sorrend a TOP-ban van
    top = list(z.mem[labels["TOP"]:labels["TOP"] + 3])
    return score, top


def motor_tail():
    """A 0.6 kiírója, 0.7-es felirattal, utána ugrás a 0x5400-ra."""
    s1 = b"\x38\x3F\x2E\x30\x37\x26\x00"          # SZIKRA
    s2 = zx("16K  SZIKRA 0.8") + b"\x00"
    s3 = zx("1 TO 8  SHIFT HI") + b"\x00"
    # LD HL,S1; LD BC,4247; CALL PUTS; LD HL,S2; LD BC,42F0; CALL PUTS
    # LD HL,S3; LD BC,row10; CALL PUTS; JP 5400
    row10 = 0x4200 + 10 * 33 + 1
    body = bytearray()
    fix = []
    def emit(data):
        body.extend(data)
    def mark(op):
        fix.append((len(body) + 1, op))
        body.extend([op, 0, 0])
    base = 0x4600 + KEEP
    emit([0x21]); body.extend([0, 0]); fix.append((len(body) - 2, "S1"))
    # I made a mess. Rebuild simply after knowing lengths.
    return None


def assemble_motor():
    base = 0x4600 + KEEP
    s1 = zx("SZIKRA") + b"\x00"
    s2 = zx("16K  SZIKRA 0.8") + b"\x00"
    s3 = zx("1 TO 8  SHIFT HI") + b"\x00"
    # layout: code, then strings
    # PUTS is local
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
    raw([0x01, 0x47, 0x42])
    imm(0xCD, "PUTS")
    imm(0x21, "S2")
    raw([0x01, 0xF0, 0x42])
    imm(0xCD, "PUTS")
    imm(0x21, "S3")
    raw([0x01, (0x4200 + 10 * 33 + 1) & 0xFF, (0x4200 + 10 * 33 + 1) >> 8])
    imm(0xCD, "PUTS")
    raw([0xC3, 0x00, 0x54])
    lab("PUTS")
    raw([0x7E, 0xB7, 0xC8, 0x02, 0x03, 0x23])
    rel(0x18, "PUTS")
    lab("S1")
    raw(s1)
    lab("S2")
    raw(s2)
    lab("S3")
    raw(s3)
    for at, name, kind in fix:
        dest = labels[name]
        if kind == "r":
            relv = dest - (base + at + 1)
            code[at] = relv & 0xFF
        else:
            code[at] = dest & 0xFF
            code[at + 1] = dest >> 8
    if KEEP + len(code) > MOTOR_LEN:
        raise SystemExit(f"motor {KEEP + len(code)}")
    return bytes(code)


def main():
    code, labels = build()
    for start, passes in ((0, 3), (5, 9), (2, 3)):
        want_score, want_top = ref_think(start, passes)
        got_score, got_top = z80_think(code, labels, start, passes)
        if got_top != want_top:
            raise SystemExit(f"eltér {start} {passes}: z80 {got_top} ref {want_top} score {got_score}")
    src = bytearray(open(os.path.join(KAZ, "szikra-by-GROK-0.6.p"), "rb").read())
    plain = bytearray(b ^ XOR for b in src[MOTOR_AT:MOTOR_AT + MOTOR_LEN])
    if plain[0] != 0x3A or plain[4] != 0x20:
        raise SystemExit("nem a 0.6 motor")
    tail = assemble_motor()
    plain[KEEP:] = tail + bytes(MOTOR_LEN - KEEP - len(tail))
    if plain[15] != 0x21 or plain[17] != 0x46:
        raise SystemExit(f"rossz belépő: {plain[15:20].hex()}")
    enc = bytes(b ^ XOR for b in plain)
    if 0x80 in enc or 0xBE in plain:
        raise SystemExit("motor 0x80")
    src[MOTOR_AT:MOTOR_AT + MOTOR_LEN] = enc
    dict_plain = bytearray(b ^ XOR for b in src[DICT_AT:DICT_AT + len(code)])
    dict_plain[:] = code
    encd = bytes(b ^ XOR for b in dict_plain)
    if 0x80 in encd or 0xBE in code:
        raise SystemExit("szótárblokk 0x80-at kapna")
    src[DICT_AT:DICT_AT + len(code)] = encd
    if src.count(0x80) != 1 or src[-1] != 0x80:
        raise SystemExit("0x80 elcsúszott")
    open(os.path.join(KAZ, "szikra-by-GROK-0.8.p"), "wb").write(src)
    name = bytes([0x38, 0x3F, 0x2E, 0x30, 0x37, 0x26 | 0x80])
    entry = bytearray(48)
    entry[0:6] = b"SZIKRA"
    size = str(len(src) + len(name)).encode()
    entry[32:32 + len(size)] = size
    open(os.path.join(KAZ, "szikra-by-GROK-0.8.t81"), "wb").write(b"EO81" + bytes(entry) + name + bytes(src))
    print(f"motor {len(tail)} motorhely, motor {len(code)} a 0x5400-on")
    print("JUPIT 3", [WORDS[i].strip() for i in ref_think(0, 3)[1]])
    print("CAR 9", [WORDS[i].strip() for i in ref_think(5, 9)[1]])


if __name__ == "__main__":
    main()
