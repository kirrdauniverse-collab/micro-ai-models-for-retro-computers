; app5.asm - chat loop: line input, keys, commands, keywords, main
RESTORED equ $6197
PRE_FLAG equ $61DB              ; 1 = predefined data (set by the builder for the test RTCHAT only)
MT_P    equ $6194
MT_I    equ $6196

; READ_LINE: fills INBUF (count + ZX codes), echoes via PUTC, ends on ENTER
READ_LINE:
        xor a
        ld (INBUF),a
RL:     call GETKEY
        cp K_ENTER
        jp z,RL_END
        cp K_DEL
        jr nz,RL_1
        call RL_DEL
        jp RL
RL_1:   cp K_UP
        jr nz,RL_2
        ld a,(VOFF)
        add a,4
        cp LOGN-21
        jr c,RL_UP
        ld a,LOGN-21
RL_UP:  ld (VOFF),a
        call REDRAW
        jp RL
RL_2:   cp K_DOWN
        jr nz,RL_3
        ld a,(VOFF)
        sub 4
        jr nc,RL_DN
        xor a
RL_DN:  ld (VOFF),a
        call REDRAW
        jp RL
RL_3:   cp K_T1
        jr c,RL_4
        cp K_T1+4
        jr nc,RL_4
        sub K_T1-1              ; 1..4
        ld (TSH),a
        ld (ST_TSH),a
        call STATUS
        jp RL
RL_4:   cp K_REAS
        jr nz,RL_F
        ld a,(GREEDY)
        xor 1
        ld (GREEDY),a
        ld (ST_GRD),a
        call STATUS
        jp RL
RL_F:   cp K_FAST
        jr nz,RL_5
        ld a,(FASTF)            ; SHIFT-F: fast mode on/off (header row 2 shows it)
        xor 1
        ld (FASTF),a
        jp RL
RL_5:   cp 64                   ; only plain character codes
        jp nc,RL
        ld b,a
        ld a,(INBUF)
        cp 28                   ; line full
        jp nc,RL
        inc a
        ld (INBUF),a
        ld hl,INBUF
        ld e,a
        ld d,0
        add hl,de
        ld (hl),b
        ld a,b
        call PUTC
        jp RL
RL_END: ld a,118
        call PUTC
        ret

; RL_DEL: remove last character
RL_DEL: ld a,(INBUF)
        or a
        ret z
        dec a
        ld (INBUF),a
        ld a,(COL)
        dec a
        ld (COL),a
        call ROWADDR
        ld a,(COL)
        ld e,a
        ld d,0
        add hl,de
        ld (hl),0
        jp REDRAW

; STATUS: settings line on screen row 1
STATUS: ld a,1
        call DF_ROW
        ld hl,S_ST1
        call PUTD
        ld a,(TSH)
        add a,28                ; n -> ZX digit code 28+n
        ld (de),a
        inc de
        ld hl,S_ST2
        call PUTD
        ld a,(GREEDY)
        or a
        ld hl,S_OFF
        jr z,ST_1
        ld hl,S_ON
ST_1:   call PUTD
        ret
S_ST1:  zs "TEMP "
S_ST2:  zs "  REASON "
S_ON:   zs "ON "
S_OFF:  zs "OFF "

; RESTORE SETTINGS from the state (after INIT)
APPLY:  push af
        ld a,44                 ; 'G': before APPLY
        call MARK
        pop af
        ld a,(ST_TSH)
        or a
        jr nz,AP_1
        ld a,1
AP_1:   ld (TSH),a
        ld a,(ST_GRD)
        ld (GREEDY),a
        ret

; MATCH: HL = $FF-terminated ZX pattern; A = 1 if it occurs in INBUF
MATCH:  ld (MT_P),hl
        xor a
        ld (MT_I),a
MT_IL:  ld a,(MT_I)
        ld c,a
        ld a,(INBUF)
        ld b,a
        ld a,c
        cp b
        jr nc,MT_NO
        ld c,0                  ; j
MT_J:   ld hl,(MT_P)
        ld e,c
        ld d,0
        add hl,de
        ld a,(hl)
        cp STR_END
        jr z,MT_YES
        ld b,a                  ; pattern char
        ld a,(MT_I)
        add a,c
        ld d,a                  ; d = i + j
        ld a,(INBUF)
        cp d
        jr c,MT_NX
        jr z,MT_NX
        ld hl,INBUF+1
        ld e,d
        ld d,0
        add hl,de
        ld a,(hl)
        cp b
        jr nz,MT_NX
        inc c
        jr MT_J
MT_NX:  ld a,(MT_I)
        inc a
        ld (MT_I),a
        jr MT_IL
MT_YES: ld a,1
        ret
MT_NO:  xor a
        ret

; keyword table: dw pattern, db kind (0 = memory event, 1 = topic), db argument
KWTAB:  dw KW_HEAD
        db 0,1
        dw KW_PAIN
        db 0,1
        dw KW_HAPPY
        db 0,2
        dw KW_LOVE
        db 0,3
        dw KW_TIRED
        db 0,4
        dw KW_RAIN
        db 1,1
        dw KW_SUN
        db 1,1
        dw KW_DOG
        db 1,2
        dw KW_CAT
        db 1,2
        dw KW_JOKE
        db 1,3
        dw KW_NUMBER
        db 1,4
        dw KWT5
        db 1,5
        dw KWT6
        db 1,6
        dw KWT7
        db 1,7
        dw KWT8
        db 1,8
        dw KWT9
        db 1,9
        dw KWT10
        db 1,10
        dw KWT11
        db 1,11
        dw KWT12
        db 1,12
        dw KWT13
        db 1,13
        dw KWT14
        db 1,14
        dw KWT15
        db 1,15
        dw KWT16
        db 1,16
        dw KWT17
        db 1,17
        dw 0
KW_HEAD: zs "HEAD"
KW_PAIN: zs "PAIN"
KW_HAPPY: zs "HAPPY"
KW_LOVE: zs "LOVE"
KW_TIRED: zs "TIRED"
KW_RAIN: zs "RAIN"
KW_SUN:  zs "SUN"
KW_DOG:  zs "DOG"
KW_CAT:  zs "CAT"
KW_JOKE: zs "JOKE"
KW_NUMBER: zs "NUMBER"
KWT5: zs "STAR"
KWT6: zs "HISTORY"
KWT7: zs "PHYSIC"
KWT8: zs "CHEMI"
KWT9: zs "SICK"
KWT10: zs "HOBBY"
KWT11: zs "CODE"
KWT12: zs "TRAVEL"
KWT13: zs "STORY"
KWT14: zs "DATE"
KWT15: zs "FUN"
KWT16: zs "RETRO"
KWT17: zs "GAME"
; topic names (LOAD names on tape), index = topic id
TOPNAME: dw 0, TN1, TN2, TN3, TN4, TN5, TN6, TN7, TN8, TN9, TN10, TN11, TN12, TN13, TN14, TN15, TN16, TN17
TN1: zs "WEATHER"
TN2: zs "ANIMALS"
TN3: zs "JOKES"
TN4: zs "NUMBERS"
TN5: zs "ASTRO"
TN6: zs "HISTORY"
TN7: zs "PHYSICS"
TN8: zs "CHEMIST"
TN9: zs "ILLNESS"
TN10: zs "HOBBY"
TN11: zs "CODING"
TN12: zs "TRAVEL"
TN13: zs "STORY"
TN14: zs "LOVE"
TN15: zs "FUN"
TN16: zs "RETRO"
TN17: zs "GAMES"

; HANDLE: A = 0 run the model, 1 quit, 2 handled (skip model)
HANDLE: ld hl,KW_QUIT
        call MATCH
        or a
        ld a,1
        ret nz
        ld hl,KW_HELP
        call MATCH
        or a
        jr z,HD_NEW
        ld hl,S_MAN
        call PUTS
        ld a,2
        ret
HD_NEW: ld hl,KW_NEW
        call MATCH
        or a
        jr z,HD_KW
        call INIT
        call APPLY
        ld hl,S_NEWC
        call PUTS
        ld a,2
        ret
HD_KW:  ld hl,KWTAB
HK_L:   ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld a,d
        or e
        jr z,HK_NO
        push hl
        push de
        ex de,hl                ; hl = pattern
        call MATCH
        pop de
        pop hl
        or a
        jr nz,HK_HIT
        inc hl                  ; skip kind
        inc hl                  ; skip arg
        jr HK_L
HK_HIT: ld a,(hl)               ; kind
        inc hl
        ld b,(hl)               ; arg
        inc hl
        or a
        jr nz,HK_TOP
        ld a,b
        call REMEMBER
        ld a,0
        ret
; topic needed: ask Y/N (Y = leave the chat and LOAD the topic block)
HK_TOP: ld a,(TOPIC)
        cp b
        ld a,0
        ret z
        ld a,b
        ld (HK_ID),a
        ld hl,S_TEMA
        call PUTS2
        call HK_NAME
        ld hl,S_YN
        call PUTS2
HK_WAIT: call GETKEY
        cp 62                   ; Y
        jr z,HK_Y
        cp 51                   ; N: keep chatting without the topic
        jr nz,HK_WAIT
        ld a,0
        ret
HK_Y:   ld hl,S_NEED2
        call PUTS2
        call HK_NAME
        ld hl,S_LOADSFX
        call PUTS
        ld a,1                  ; quit to BASIC: LOAD the topic, then RUN
        ret
; HK_NAME: prints the name of topic HK_ID
HK_NAME: ld a,(HK_ID)
        add a,a
        ld e,a
        ld d,0
        ld hl,TOPNAME
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        ex de,hl
        jp PUTS2
HK_ID:  db 0
HK_NO:  xor a
        ret
KW_QUIT: zs "QUIT"
KW_HELP: zs "HELP"
KW_NEW:  zs "NEW"
S_NEWC:  zs "NEW CHAT."
S_NEED:  zs "TOPIC: TAPE NEEDED. LOAD {Q}"
S_LOADSFX: zs "{Q} THEN RUN"
S_TEMA:  zs "TOPIC: "
S_YN:    zs " LOAD? Y/N"
S_NEED2: zs "LOAD {Q}"

; REMEMBER: A = event type; stores it with today's key and weekday, saves
REMEMBER:
        ld (ST_EVT),a
        call TODAYKEY
        ld (ST_EKEY),hl
        ld a,(ST_WD)
        ld (ST_EWD),a
        call ST_SAVE
        ld hl,S_REM
        call PUTS
        ret
S_REM:  zs "REMEMBERED."

; GREETING after setup or restore
GREET:  push af
        ld a,45                 ; 'H': before GREET
        call STEP
        pop af
        ld hl,S_HI
        call PUTS2
        ld hl,ST_NAME
        ld b,8
GR_N:   ld a,(hl)
        cp 0
        jr z,GR_S
        inc hl
        call PUTC
        djnz GR_N
GR_S:   ld hl,S_HI2
        call PUTS
        ret
S_HI:   zs "HELLO "
S_THINK: zs "THINKING..."
S_HI2:  zs ". HELP, QUIT"

; QUIT message (state already saved in ST_SAVE)
QUITMSG: ld hl,S_Q1
        call PUTS
        ret
S_Q1:   zn "SAVED. REWIND THE TAPE,"
        db STR_NL
        zn "THEN IN BASIC:"
        db STR_NL
        zs "SAVE {Q}RTCHAT{Q}"

; APP: main flow
; LOADER (LDR_FLAG = 1 only in the RTLOAD image): asks the user data, saves it to
; the protected area $7F00 and stops, so the user can NEW + LOAD the engine.
LDR_FLAG equ $61DA
LOADER: call ASK_MANUAL
        call SETUP
        call ST_SAVE
        ld hl,S_L1
        call PUTS
        ld hl,S_L2
        call PUTS
        ld hl,S_L3
        call PUTS
        ld hl,S_L4
        call PUTS
        ret
S_NOST: zs "NO SAVED DATA: ENTER AGAIN"
S_L1:  zs "DONE: DATA SAVED"
S_L2:  zs "1. START THE TAPE (PLAY)"
S_L3:  zs "2. TYPE: LOAD {Q}RTCHAT{Q}, ENTER"
S_L4:  zs "3. THEN TYPE: RUN, ENTER"

APP:    push af
        ld a,38                 ; 'A' stage marker (v1.1.9-diag)
        call MARK
        pop af
        ld hl,MODEL             ; model check: 'RTLM' must be at MODEL
        ld a,(hl)
        cp 'R'
        jp nz,NOMODEL
        inc hl
        ld a,(hl)
        cp 'T'
        jp nz,NOMODEL
        call ST_LOAD           ; read the saved state before the screen is cleared
        ld (RESTORED),a
        xor a
        ld (HDR_ON),a
        ld (FASTF),a            ; SLOW (display on) unless SHIFT-F
        ld hl,0
        ld (SESS_TOK),hl
        ld a,(LDR_FLAG)         ; v1.1.15: the logo/version screen is only for the loader
        or a
        jr z,AP_NOTITLE
        call TITLE
        jr AP_TDONE
AP_NOTITLE: call CLS
AP_TDONE: push af
        ld a,40                 ; 'C': title done
        call MARK
        pop af
        ld a,(LDR_FLAG)
        or a
        jp nz,LOADER
        ld a,(TOPIC_ID)
        ld (TOPIC),a
        ld a,(RESTORED)
        or a
        jr z,AP_NEW
        ld a,(ST_MIN)           ; v1.1.19: no prompts here, the saved clock is used
        ld e,a
        ld a,(ST_HOUR)
        call SET_CLOCK
        call ST_SAVE
        call INIT
        call APPLY
        call GREET
        call EVENT_CHECK
        jr AP_GO
AP_NEW: push af
        ld a,41                 ; 'D': new-data path
        call MARK
        pop af
        ld hl,S_NOST            ; v1.1.8-diag: no saved state found -> the data is asked again
        call PUTS
        call ASK_MANUAL
        call SETUP
        call INIT
        call APPLY
        call GREET
AP_GO:  push af
        ld a,46                 ; 'I': chat loop, before input
        call STEP
        pop af
        call CH_OPEN            ; inverse header row with the time
        ld hl,S_PROMPT
        call PUTS2
        call READ_LINE
        call HANDLE
        cp 1
        jr z,AP_QUIT
        cp 2
        jr z,AP_GO2
        ; v1.1.17: THINKING... no longer printed in the chat (it takes a line)
        call FAQ_TRY            ; v1.1.20: a known question gets its answer
        or a
        jr z,AP_NOFAQ
        xor a
        ld (NOUT),a
        ld hl,0
        ld (GFR),hl
        call INFO
        jr AP_GO2
AP_NOFAQ: ld hl,0                 ; v1.1.16: reply frames counter for the info line
        ld (GFR),hl
        call GEN
        call INFO
AP_GO2: call CH_CLOSE           ; header row gets BE / KI / V
        jr AP_GO
AP_QUIT: call CH_CLOSE
        call ST_SAVE
        call QUITMSG
        ret
S_PROMPT: zs "> "


; FAQ (v1.2.0): 6-bit packed knowledge table. $6F00..$6F3F: 6-bit code -> ZX code;
; $6F40.. bit stream: key codes, 63, answer codes, 62; 61 = end. Decoded on the fly.
FAQ_MAP equ $6F00
FQ_BS   equ $6F40
FQ_P    equ $61DB               ; 2 bytes: bit position in the stream
; FQ_NX: A = next 6-bit code from the stream (keeps BC, DE, HL except A)
FQ_NX:  push bc
        push de
        ld hl,(FQ_P)
        push hl
        ld bc,6
        add hl,bc
        ld (FQ_P),hl
        pop hl
        ld a,l
        and 7
        ld c,a                  ; bit offset inside the byte
        srl h
        rr l
        srl h
        rr l
        srl h
        rr l                    ; HL = byte index
        ld de,FQ_BS
        add hl,de
        ld a,(hl)
        inc hl
        ld l,(hl)
        ld h,a                  ; HL = two bytes
        ld a,c
        or a
        jr z,FQ_D
FQ_S:   add hl,hl
        dec c
        jr nz,FQ_S
FQ_D:   ld a,h
        srl a
        srl a                   ; the 6 bits at the top
        pop de
        pop bc
        ret
; FAQ_TRY: INBUF = the typed line -> A = 1 if an answer was printed, else 0
FAQ_TRY: ld a,(INBUF)
        ld b,a
        or a
        ret z
        ld hl,INBUF
        ld e,b
        ld d,0
        add hl,de               ; HL = last typed character
        ld a,(hl)
        cp 15                   ; '?' is ignored at the end
        jr z,FT_S
        cp 27                   ; '.' is ignored at the end
        jr nz,FT_GO
FT_S:   dec b
        jr nz,FT_GO
        xor a
        ret
FT_GO:  ld hl,0
        ld (FQ_P),hl
FQ_E:   call FQ_NX
        cp 61
        jp z,FQ_NO
        ld c,b                  ; C = typed characters left
        ld de,INBUF+1
        jr FQ_K
FQ_L:   call FQ_NX
FQ_K:   cp 63
        jr z,FQ_KEND
        ld l,a
        ld h,$6F
        ld a,(hl)               ; A = ZX code of the key character
        ld h,a
        ld a,c
        or a
        jr z,FQ_MISS            ; typed text is shorter
        ld a,(de)
        cp h
        jr nz,FQ_MISS
        inc de
        dec c
        jr FQ_L
FQ_KEND: ld a,c
        or a
        jr nz,FQ_MISS
        ld a,118                ; newline after the typed line
        call PUTC
FQ_ANS: call FQ_NX
        cp 62
        jr z,FQ_OK
        cp 60
        jr z,FQ_WD              ; # = weekday name
        cp 59
        jr z,FQ_DY              ; @ = day of the month
        cp 58
        jr z,FQ_MO              ; % = month number
        cp 57
        jr z,FQ_TM              ; $ = HH:MM
        ld l,a
        ld h,$6F
        ld a,(hl)
        call PUTC
        jr FQ_ANS
FQ_WD:  ld a,(ST_WD)
        call WD_NAME
        call PUTS2
        jr FQ_ANS
FQ_DY:  ld a,(ST_DAY)
        call PRN2
        jr FQ_ANS
FQ_MO:  ld a,(ST_MON)
        call PRN2
        jr FQ_ANS
FQ_TM:  ld hl,(CLK_MIN)
        call HM_SPLIT           ; A = hour, E = minute
        push de
        call PRN2
        ld a,14                 ; ':'
        call PUTC
        pop de
        ld a,e
        call PRN2
        jr FQ_ANS
FQ_OK:  ld a,118                ; newline after the answer
        call PUTC
        ld a,1
        ret
FQ_MISS: call FQ_NX             ; skip the rest of this entry (up to its answer end)
        cp 62
        jr nz,FQ_MISS
        jp FQ_E
FQ_NO:  xor a
        ret

; MARK (v1.1.9-diag): A = ZX code written to D-file row 1, col 31; keeps all other registers
MARK:   push hl
        ld hl,DFILE+1+33+31
        ld (hl),a
        pop hl
        ret

; STEP (v1.1.12-diag): MARK, then waits until a key is pressed and released (the program stops here)
STEP:   jp MARK                ; v1.1.14: stops removed, marks only

; INFO (v1.1.16): one line after each reply: T hh:mm V ss S KI nn BE nn
; (time, reply seconds, generated characters, typed characters)
INFO:   ld hl,S_IT
        call PUTS2
        ld hl,(CLK_MIN)
        call HM_SPLIT          ; A = hour, E = minute
        push de
        call PRN2
        ld a,14                ; ':'
        call PUTC
        pop de
        ld a,e
        call PRN2
        ld hl,S_IV
        call PUTS2
        ld hl,(GFR)
        ld de,50               ; PAL frames per second
        call DIVMOD            ; BC = seconds
        ld a,b
        or a
        ld a,c
        jr z,INF_S
        ld a,99
INF_S:  call PRN2
        ld hl,S_IK
        call PUTS2
        ld a,(NOUT)
        call PRN2
        ld hl,S_IB
        call PUTS2
        ld a,(INBUF)
        call PRN2
        ld hl,S_IE
        jp PUTS                ; ends the line
S_IT:  zs "T "
S_IV:  zs " V "
S_IK:  zs " S KI "
S_IB:  zs " BE "
S_IE:  zs ""
; PRN2: A = 0..99 (larger values show 99) -> two ZX digits
PRN2:   cp 100
        jr c,PR_OK
        ld a,99
PR_OK:  ld c,0
PR_T:   cp 10
        jr c,PR_D
        sub 10
        inc c
        jr PR_T
PR_D:   push af
        ld a,c
        add a,28
        call PUTC
        pop af
        add a,28
        call PUTC
        ret

NOMODEL: call CLS
        ld hl,S_NOMOD
        call PUTS
        ret
S_NOMOD: zs "ERROR: NO MODEL IN MEMORY"
