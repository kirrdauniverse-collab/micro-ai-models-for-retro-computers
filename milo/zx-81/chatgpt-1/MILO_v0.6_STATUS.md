# MILO v0.6 — status correction

The file previously published as `MILO_v0.6_ZX81_UI.t81` was not a functioning v0.6 build. It was derived from the v0.5 binary and did not implement the DRAW command or the redesigned chat interface.

It has been removed from this branch to prevent further testing of a misleading artifact.

## Stable reference

Use the verified, user-tested v0.5 build from branch `milo/zx81-v0.5-stability`:
`milo/zx-81/chatgpt-1/MILO_v0.5_ZX81.t81`

## Required work before a new T81 is published

1. Preserve the v0.5 engine and chat loop as the known-good baseline.
2. Implement an explicit command dispatcher for DRAW/STORY/PROGRAM/GAME; unknown commands must return a message and return to the input loop, never hang.
3. Implement scene parsing and primitive drawing separately, with bounded coordinates and D-file-safe writes.
4. Redesign the chat renderer only after its memory map and row ownership are proven.
5. Assemble a single T81 and perform binary/layout checks before asking the user to test it.

No replacement T81 is claimed ready in this commit.
