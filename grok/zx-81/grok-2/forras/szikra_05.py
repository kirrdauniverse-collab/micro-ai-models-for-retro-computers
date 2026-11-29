# -*- coding: utf-8 -*-
"""SZIKRA 0.5 — a 0.4 lefagyásának két bájtjavítása.

A 0.4 a GLM v0.4 gépi kódja. Annak az első utasítása LD SP,0x5400.
A ZX81 képernyő-megszakítása erre a veremre ment, és a gép megállt.
A 0.5 ezt a három bájtot (31 00 54) nullázza, a ROM verme marad.

A 0.4 NXTLIN-je a képernyőre mutatott (0x53DE), nem a programra.
A 0.5 a program első sorára állítja (0x407D).

A felirat utolsó jegye 4 helyett 5. Minden más bájt a 0.4-é.
"""
import os
import sys

XOR = 0x3E
MOTOR_AT = 0x1F5
SPLASH_AT = 0x90
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KAZ = os.path.join(ROOT, "kazettak")

ASCII2ZX = bytes([
    0x00, 0x16, 0x0B, 0x16, 0x0D, 0x16, 0x16, 0x16, 0x10, 0x11, 0x17, 0x15, 0x1A, 0x16, 0x1B, 0x18,
    0x1C, 0x1D, 0x1E, 0x1F, 0x20, 0x21, 0x22, 0x23, 0x24, 0x25, 0x0E, 0x19, 0x13, 0x14, 0x12, 0x0F,
    0x16, 0x26, 0x27, 0x28, 0x29, 0x2A, 0x2B, 0x2C, 0x2D, 0x2E, 0x2F, 0x30, 0x31, 0x32, 0x33, 0x34,
    0x35, 0x36, 0x37, 0x38, 0x39, 0x3A, 0x3B, 0x3C, 0x3D, 0x3E, 0x3F, 0x16, 0x16, 0x16, 0x16, 0x16,
    0x16, 0x26, 0x27, 0x28, 0x29, 0x2A, 0x2B, 0x2C, 0x2D, 0x2E, 0x2F, 0x30, 0x31, 0x32, 0x33, 0x34,
    0x35, 0x36, 0x37, 0x38, 0x39, 0x3A, 0x3B, 0x3C, 0x3D, 0x3E, 0x3F, 0x16, 0x16, 0x16, 0x16, 0x16,
])


def zx_name(text):
    raw = [ASCII2ZX[ord(c) - 32] for c in text]
    raw[-1] |= 0x80
    return bytes(raw)


def t81(pdata):
    name = zx_name("SZIKRA")
    entry = bytearray(48)
    entry[0:6] = b"SZIKRA"
    size = str(len(pdata) + len(name)).encode("ascii")
    entry[32:32 + len(size)] = size
    return b"EO81" + bytes(entry) + name + pdata


def main():
    src = open(os.path.join(KAZ, "szikra-by-GROK-0.4.p"), "rb").read()
    data = bytearray(src)
    off = 0x4082 - 0x4009
    if bytes(data[off:off + 3]) != b"\x31\x00\x54":
        raise SystemExit(f"nincs LD SP a belépésen: {bytes(data[off:off+3]).hex()}")
    data[off:off + 3] = b"\x00\x00\x00"
    n = 0x4029 - 0x4009
    if bytes(data[n:n + 2]) != b"\xde\x53":
        raise SystemExit(f"nem a 0.4 NXTLIN: {bytes(data[n:n+2]).hex()}")
    data[n:n + 2] = b"\x7d\x40"
    at = MOTOR_AT + SPLASH_AT
    plain = bytes(b ^ XOR for b in data[at:at + 15])
    if plain != b"16K  SZIKRA 0.4":
        raise SystemExit(f"nem a 0.4 felirat: {plain!r}")
    data[at + 14] = ord("5") ^ XOR
    if data.count(0x80) != 1 or data[-1] != 0x80:
        raise SystemExit("0x80 elcsúszott")
    out = bytes(data)
    open(os.path.join(KAZ, "szikra-by-GROK-0.5.p"), "wb").write(out)
    open(os.path.join(KAZ, "szikra-by-GROK-0.5.t81"), "wb").write(t81(out))
    print("0.5 kész", len(out))


if __name__ == "__main__":
    main()
