#!/usr/bin/env python3
"""Small self-contained ZX81 .P/.T81 frame builder used by MILO v0.3.

The image starts at $4009 and contains the saved ZX81 system area,
BASIC program, expanded display file, empty variable area and the
parked MILO blob before E_LINE.
"""

RAM_BASE = 0x4009
PROG = 0x407D
NEWLINE = 0x76
D_FILE_OFF = 3
DF_CC_OFF = 5
VARS_OFF = 7
E_LINE_OFF = 11
CH_ADD_OFF = 13
X_PTR_OFF = 15
STKBOT_OFF = 17
STKEND_OFF = 19
DF_SZ_OFF = 25
S_TOP_OFF = 26
LAST_K_OFF = 28
MARGIN_OFF = 31
NXTLIN_OFF = 32
OLDPPC_OFF = 34
SEED_OFF = 41
FRAMES_OFF = 43
CDFLAG_OFF = 50
SYSTEM_SIZE = 116


def put16(b, off, value):
    b[off] = value & 0xFF
    b[off + 1] = (value >> 8) & 0xFF


def zx_digits(value):
    return bytes(0x1C + int(ch) for ch in str(value))


def build_line(number, text):
    body = bytes(text) + bytes((NEWLINE,))
    if len(body) > 0xFFFF:
        raise ValueError("BASIC line too long")
    return bytes(((number >> 8) & 0xFF, number & 0xFF,
                  (len(body) >> 8) & 0xFF, len(body) & 0xFF)) + body


def build_image(lines, blobs=()):
    program = b''.join(build_line(n, text) for n, text in lines)
    program_start = PROG
    dfile = program_start + len(program)

    # Full 16K display file: opening NEWLINE + 24 rows of 32 chars + NEWLINE.
    display = bytearray((NEWLINE,))
    for _ in range(24):
        display += bytes(32)
        display.append(NEWLINE)
    assert len(display) == 793

    vars_addr = dfile + len(display)

    # The empty variable area starts with the $80 end marker.
    # E_LINE is moved to the end of the complete saved image so the MILO
    # parked blob is included in the cassette image.
    image_end = max((addr + len(data) for addr, data in blobs),
                    default=vars_addr + 1)
    if image_end < vars_addr + 1:
        image_end = vars_addr + 1

    img = bytearray(image_end - RAM_BASE)
    img[0] = 0                         # VERSN
    put16(img, D_FILE_OFF, dfile)
    put16(img, DF_CC_OFF, dfile + 1)
    put16(img, VARS_OFF, vars_addr)
    put16(img, E_LINE_OFF, image_end)
    put16(img, CH_ADD_OFF, image_end)
    put16(img, X_PTR_OFF, 0)
    put16(img, STKBOT_OFF, image_end)
    put16(img, STKEND_OFF, image_end)
    img[DF_SZ_OFF] = 2
    put16(img, S_TOP_OFF, 1)
    put16(img, LAST_K_OFF, 0)
    img[MARGIN_OFF] = 55
    put16(img, NXTLIN_OFF, program_start)
    put16(img, OLDPPC_OFF, 0)
    put16(img, SEED_OFF, 1)
    put16(img, FRAMES_OFF, 0xFFFF)
    img[CDFLAG_OFF] = 0xC0             # slow/display mode

    p = program_start - RAM_BASE
    img[p:p + len(program)] = program
    p = dfile - RAM_BASE
    img[p:p + len(display)] = display
    img[vars_addr - RAM_BASE] = 0x80

    for addr, data in blobs:
        if addr < RAM_BASE or addr + len(data) > 0x8000:
            raise ValueError("blob outside 16K RAM: 0x%04X" % addr)
        off = addr - RAM_BASE
        img[off:off + len(data)] = data

    return bytes(img), dfile
