# MILO v0.6 — status correction and DRAW hang diagnosis

The file previously published as `MILO_v0.6_ZX81_UI.t81` was not a functioning v0.6 build. It was derived from the v0.5 binary and did not implement the DRAW command or the redesigned chat interface. It has been removed from this branch to prevent further testing of a misleading artifact.

## User-visible failure

The user entered `DRAW` and the machine stopped responding. This is consistent with the feature not being implemented: the available command dispatcher has no DRAW/STORY/PROGRAM/GAME branch. In the existing assembly, the explicit command path is entered only when the first input byte is the ZX81 slash code (`0x18`); the dispatcher then checks only HELP, TOPICS, TEMP, REASON, MEM, SAVE, QUIT, FORGET and COFFEE. Plain `DRAW` is sent through the ordinary knowledge matcher instead of a creative handler.

That explains why no drawing can occur. It does not yet prove the exact low-level cause of the apparent lock-up; that requires emulator tracing against the exact T81 loaded by the user. Do not claim that a DRAW fix exists until a new binary has been built and tested.

## Stable reference

Use the verified, user-tested v0.5 build from branch `milo/zx81-v0.5-stability`:
`milo/zx-81/chatgpt-1/MILO_v0.5_ZX81.t81`

## Required work before a new T81 is published

1. Preserve the v0.5 engine and chat loop as the known-good baseline.
2. Add safe command recognition for plain DRAW/STORY/PROGRAM/GAME requests as well as slash-prefixed commands.
3. Ensure every recognized creative command returns to the input loop on success, invalid syntax, or unsupported requests. No unbounded parser loops.
4. Implement DRAW scene parsing and primitive drawing separately, with bounded coordinates and D-file-safe writes.
5. Add object grammars as compact primitive recipes; support multi-object scenes, overlap/layer order, size, horizontal/vertical position, fill and text.
6. Implement STORY and PROGRAM using reusable frames, genre profiles, streamed output and bounded state.
7. Redesign the chat renderer only after its memory map and row ownership are proven.
8. Assemble one T81 and perform binary/layout checks before asking the user to test it.

## Build limitation / release gate

The checked-in build script imports the ZX81 knowledge-bank builder and T81 framing utilities from the legacy `pico-ai/retro-tinyllm/tools` tree and requires the `z80` assembler package. A source edit alone is not a testable release. A new T81 must not be published until those exact build inputs are available, the image is assembled, and its payload/layout are verified.

No replacement T81 is currently claimed ready.
