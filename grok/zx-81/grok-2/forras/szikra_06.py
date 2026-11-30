# -*- coding: utf-8 -*-
"""SZIKRA 0.6 — a felirat utáni néma hurok helyére billentyűfigyelő.

A 0.5 a splash után JR $ -t futtat. Ezért látszik a név, és nincs válasz.
A motor 160 bájtos helye megmarad. Az első 17 bájt (üzemmód és a három
szalag-hívás) változatlan. A helyére egy rövid kiíró és egy portolvasó kerül.

A képernyőn, indulás után: PRESS A KEY
Az első lenyomott gombra: I HEAR YOU
"""
import os

XOR = 0x3E
MOTOR_AT = 0x1F5
MOTOR_LEN = 160
KEEP = 17
ORG = 0x4600
HERE = os.path.dirname(os.path.abspath(__file__))
KAZ = os.path.join(os.path.dirname(HERE), "kazettak")


def zx(text):
    out = []
    for ch in text:
        if ch == " ":
            out.append(0x00)
        elif ch == ".":
            out.append(0x1B)
        elif "0" <= ch <= "9":
            out.append(0x1C + ord(ch) - 48)
        elif "A" <= ch <= "Z":
            out.append(0x26 + ord(ch) - 65)
        else:
            raise SystemExit(f"nincs ZX81 kód: {ch!r}")
    out.append(0x00)
    return bytes(out)


def asm(blob):
    """Egyszerű összerakó: a címkéket a blob végén oldja fel."""
    code = bytearray()
    fix = []
    labels = {}
    for item in blob:
        if isinstance(item, str):
            labels[item] = ORG + KEEP + len(code)
            continue
        op, *args = item
        if op == "ldhl":
            fix.append((len(code) + 1, args[0]))
            code += b"\x21\x00\x00"
        elif op == "ldbc":
            code += bytes([0x01, args[0] & 0xFF, args[0] >> 8])
        elif op == "call":
            fix.append((len(code) + 1, args[0]))
            code += b"\xCD\x00\x00"
        elif op == "jr":
            fix.append((len(code) + 1, args[0], "jr"))
            code += b"\x18\x00"
        elif op == "jrz":
            fix.append((len(code) + 1, args[0], "jr"))
            code += b"\x28\x00"
        elif op == "jrnz":
            fix.append((len(code) + 1, args[0], "jr"))
            code += b"\x20\x00"
        elif op == "raw":
            code += args[0]
        elif op == "db":
            code += args[0]
        else:
            raise SystemExit(op)
    for item in fix:
        at, name = item[0], item[1]
        dest = labels[name]
        if len(item) == 3:
            rel = dest - (ORG + KEEP + at + 1)
            if not -128 <= rel <= 127:
                raise SystemExit(f"jr túl messze: {name}")
            code[at] = rel & 0xFF
        else:
            code[at] = dest & 0xFF
            code[at + 1] = dest >> 8
    return bytes(code)


def motor_tail():
    row10 = 0x4200 + 10 * 33 + 2
    row12 = 0x4200 + 12 * 33 + 2
    return asm([
        ("ldhl", "S1"),
        ("ldbc", 0x4247),
        ("call", "PUTS"),
        ("ldhl", "S2"),
        ("ldbc", 0x42F0),
        ("call", "PUTS"),
        ("ldhl", "S3"),
        ("ldbc", row10),
        ("call", "PUTS"),
        "WAIT",
        ("call", "SCAN"),
        ("jrz", "WAIT"),
        ("ldhl", "S4"),
        ("ldbc", row12),
        ("call", "PUTS"),
        "STOP",
        ("jr", "STOP"),
        "PUTS",
        ("raw", bytes([0x7E, 0xB7, 0xC8, 0x02, 0x23, 0x03])),
        ("jr", "PUTS"),
        "SCAN",
        ("ldbc", 0xFEFE),
        ("raw", bytes([0x16, 0x08])),          # LD D,8
        "ROW",
        ("raw", bytes([0xED, 0x78, 0xE6, 0x1F, 0xFE, 0x1F, 0xC0])),
        ("raw", bytes([0xCB, 0x00, 0x15])),    # RLC B; DEC D
        ("jrnz", "ROW"),
        ("raw", bytes([0xAF, 0xC9])),          # XOR A; RET
        "S1", ("db", zx("SZIKRA")),
        "S2", ("db", zx("16K  SZIKRA 0.6")),
        "S3", ("db", zx("PRESS A KEY")),
        "S4", ("db", zx("I HEAR YOU")),
    ])


def main():
    src = bytearray(open(os.path.join(KAZ, "szikra-by-GROK-0.5.p"), "rb").read())
    plain = bytearray(b ^ XOR for b in src[MOTOR_AT:MOTOR_AT + MOTOR_LEN])
    tail = motor_tail()
    if KEEP + len(tail) > MOTOR_LEN:
        raise SystemExit(f"nem fér el: {KEEP + len(tail)}")
    # az első 17 bájt a 0.5 motorjából: üzemmód + három hívás
    if plain[0] != 0x3A or plain[4] != 0x20:
        raise SystemExit(f"nem a várt motor-eleje: {bytes(plain[:8]).hex()}")
    plain[KEEP:] = tail + bytes(MOTOR_LEN - KEEP - len(tail))
    if 0x76 in plain or 0xBE in plain:
        raise SystemExit("tilos bájt a motorban")
    enc = bytes(b ^ XOR for b in plain)
    if 0x80 in enc:
        raise SystemExit("a kódolt motor 0x80-at tartalmaz")
    src[MOTOR_AT:MOTOR_AT + MOTOR_LEN] = enc
    if src.count(0x80) != 1 or src[-1] != 0x80:
        raise SystemExit("0x80 elcsúszott")
    out = os.path.join(KAZ, "szikra-by-GROK-0.6.p")
    open(out, "wb").write(src)
    # a 0.5 t81-burkolója: EO81 + 48 bájt + ZX81 név + p
    name = bytes([0x38, 0x3F, 0x2E, 0x30, 0x37, 0x26 | 0x80])  # SZIKRA
    entry = bytearray(48)
    entry[0:6] = b"SZIKRA"
    size = str(len(src) + len(name)).encode("ascii")
    entry[32:32 + len(size)] = size
    open(os.path.join(KAZ, "szikra-by-GROK-0.6.t81"), "wb").write(b"EO81" + bytes(entry) + name + bytes(src))
    print(f"motor-szabad volt {MOTOR_LEN - KEEP}, kód {len(tail)} bájt")


if __name__ == "__main__":
    main()
