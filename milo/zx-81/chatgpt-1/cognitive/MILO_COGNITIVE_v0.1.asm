; MILO COGNITIVE CORE v0.1
; Independent experimental engine for the ZX81 16K.
; This is NOT the Mistral/AI16 engine.
;
; Interface:
;   HL = address of zero-terminated uppercase ASCII question
;   DE = address of 96-byte output buffer
;   call MILO_THINK
;   A  = 0 if no answer, 1 if answer produced
;   output is zero-terminated uppercase ASCII
;
; Build target: Z80 assembler, ORG 0x5C00.
; The host UI, ZX81 character conversion and T81 packer are separate.
;
        org     0x5C00

INPUT_PTR       equ 0x7A00
OUTPUT_PTR      equ 0x7A02
SCAN_PTR        equ 0x7A04
MATCH_PTR       equ 0x7A06
OUT_COUNT       equ 0x7A08
TMP             equ 0x7A09

MILO_THINK:
        ld      (INPUT_PTR),hl
        push    hl
        ex      de,hl
        ld      (OUTPUT_PTR),hl
        pop     hl
        xor     a
        ld      (OUT_COUNT),a

        ; First pass: explicit question forms.
        ld      de, Q_WHAT
        call    FIND_TEXT
        jr      c, mt_hello

        ; The question contains "WHAT IS". Identify a known subject.
        ld      hl,(INPUT_PTR)
        ld      de, W_SUN
        call    FIND_TEXT
        jr      c, mt_earth
        ld      hl, R_SUN
        call    EMIT
        jr      mt_done

mt_earth:
        ld      hl,(INPUT_PTR)
        ld      de, W_EARTH
        call    FIND_TEXT
        jr      c, mt_moon
        ld      hl, R_EARTH
        call    EMIT
        jr      mt_done

mt_moon:
        ld      hl,(INPUT_PTR)
        ld      de, W_MOON
        call    FIND_TEXT
        jr      c, mt_mars
        ld      hl, R_MOON
        call    EMIT
        jr      mt_done

mt_mars:
        ld      hl,(INPUT_PTR)
        ld      de, W_MARS
        call    FIND_TEXT
        jr      c, mt_star
        ld      hl, R_MARS
        call    EMIT
        jr      mt_done

mt_star:
        ld      hl,(INPUT_PTR)
        ld      de, W_STAR
        call    FIND_TEXT
        jr      c, mt_planet
        ld      hl, R_STAR
        call    EMIT
        jr      mt_done

mt_planet:
        ld      hl,(INPUT_PTR)
        ld      de, W_PLANET
        call    FIND_TEXT
        jr      c, mt_unknown_what
        ld      hl, R_PLANET
        call    EMIT
        jr      mt_done

mt_unknown_what:
        ld      hl, R_UNKNOWN
        call    EMIT
        jr      mt_done

mt_hello:
        ld      hl,(INPUT_PTR)
        ld      de, W_HELLO
        call    FIND_TEXT
        jr      c, mt_why
        ld      hl, R_HELLO
        call    EMIT
        jr      mt_done

mt_why:
        ld      hl,(INPUT_PTR)
        ld      de, Q_WHY
        call    FIND_TEXT
        jr      c, mt_is
        ld      hl, R_WHY
        call    EMIT
        jr      mt_done

mt_is:
        ; Small relational verifier: "IS SUN A STAR" and "IS EARTH A PLANET".
        ld      hl,(INPUT_PTR)
        ld      de, W_SUN_STAR
        call    FIND_TEXT
        jr      c, mt_is_earth
        ld      hl, R_YES
        call    EMIT
        jr      mt_done

mt_is_earth:
        ld      hl,(INPUT_PTR)
        ld      de, W_EARTH_PLANET
        call    FIND_TEXT
        jr      c, mt_is_moon
        ld      hl, R_YES
        call    EMIT
        jr      mt_done

mt_is_moon:
        ld      hl,(INPUT_PTR)
        ld      de, W_MOON_PLANET
        call    FIND_TEXT
        jr      c, mt_no
        ld      hl, R_NO
        call    EMIT
        jr      mt_done

mt_no:
        ld      hl,(INPUT_PTR)
        ld      de, Q_IS
        call    FIND_TEXT
        jr      c, mt_fallback
        ld      hl, R_UNSURE
        call    EMIT
        jr      mt_done

mt_fallback:
        ld      hl, R_FALLBACK
        call    EMIT

mt_done:
        ld      hl,(OUTPUT_PTR)
        ld      a,(OUT_COUNT)
        or      a
        jr      z, mt_empty
        add     hl,de
        ld      (hl),0
        ld      a,1
        ret
mt_empty:
        xor     a
        ret

; FIND_TEXT
; HL = zero-terminated source, DE = zero-terminated needle
; Carry set if needle is not present; clear if found.
; Preserves BC, DE; returns HL undefined.
FIND_TEXT:
        push    bc
        push    de
        ld      (SCAN_PTR),hl
        push    de
        pop     hl
        ld      (MATCH_PTR),hl
ft_next:
        ld      hl,(SCAN_PTR)
        ld      a,(hl)
        or      a
        jr      z,ft_miss
        ld      hl,(MATCH_PTR)
        push    hl
        pop     de
ft_cmp:
        ld      a,(de)
        or      a
        jr      z,ft_hit
        ld      b,a
        ld      a,(hl)
        cp      b
        jr      nz,ft_advance
        inc     hl
        inc     de
        jr      ft_cmp
ft_advance:
        ld      hl,(SCAN_PTR)
        inc     hl
        ld      (SCAN_PTR),hl
        jr      ft_next
ft_hit:
        pop     de
        pop     bc
        or      a
        ret
ft_miss:
        pop     de
        pop     bc
        scf
        ret

; EMIT copies a zero-terminated response to the output buffer.
EMIT:
        push    hl
        ld      hl,(OUTPUT_PTR)
        ld      a,(OUT_COUNT)
        ld      e,a
        ld      d,0
        add     hl,de
        ex      de,hl
        pop     hl
em_loop:
        ld      a,(hl)
        or      a
        jr      z,em_done
        ld      (de),a
        inc     hl
        inc     de
        ld      a,(OUT_COUNT)
        inc     a
        ld      (OUT_COUNT),a
        cp      95
        jr      c,em_loop
em_done:
        ret

; Query markers and known vocabulary.
Q_WHAT:         db "WHAT IS",0
Q_WHY:          db "WHY",0
Q_IS:           db "IS",0
W_HELLO:        db "HELLO",0
W_SUN:          db "SUN",0
W_EARTH:        db "EARTH",0
W_MOON:         db "MOON",0
W_MARS:         db "MARS",0
W_STAR:         db "STAR",0
W_PLANET:       db "PLANET",0
W_SUN_STAR:     db "IS SUN A STAR",0
W_EARTH_PLANET: db "IS EARTH A PLANET",0
W_MOON_PLANET:  db "IS MOON A PLANET",0

; Knowledge facts: subject -> class/property -> generated sentence.
R_HELLO:        db "HELLO. I AM MILO. ASK ME ABOUT SPACE.",0
R_SUN:          db "THE SUN IS A STAR. IT MAKES LIGHT AND HEAT.",0
R_EARTH:        db "EARTH IS A PLANET. IT ORBITS THE SUN.",0
R_MOON:         db "THE MOON IS EARTHS NATURAL SATELLITE.",0
R_MARS:         db "MARS IS A PLANET. IT IS OFTEN CALLED THE RED PLANET.",0
R_STAR:         db "A STAR IS A HOT BALL OF GAS THAT MAKES LIGHT.",0
R_PLANET:       db "A PLANET ORBITS A STAR AND DOES NOT MAKE ITS OWN LIGHT.",0
R_WHY:          db "ASK A SPECIFIC WHY QUESTION. I WILL TRY TO CONNECT KNOWN FACTS.",0
R_YES:          db "YES. THAT RELATION IS IN MY KNOWLEDGE.",0
R_NO:           db "NO. THAT RELATION DOES NOT MATCH MY KNOWLEDGE.",0
R_UNSURE:       db "I DO NOT KNOW THAT RELATION YET. TEACH ME A FACT.",0
R_UNKNOWN:      db "I KNOW A FEW SPACE FACTS. TRY SUN, EARTH, MOON OR MARS.",0
R_FALLBACK:     db "I DO NOT KNOW YET. TRY WHAT IS SUN OR WHAT IS EARTH.",0
