# MILO v0.5 — ZX81 stability patch

Base: MILO v0.4 T81 (15437 bytes), preserved unchanged on its original branch.

## Changes
- HELP pages at $7100, $7180 and $7200 now have explicit $FF terminators at their final reserved bytes. The old strings had no terminators, while the HELP routine used the unbounded 0xFF-terminated printer; this allowed it to run into following memory and hang.
- Chat history renderer now draws 20 rows ($02-$15), leaving row 22 for the input editor and row 23 for transient UI. Previously it rendered 22 rows and crossed into the reserved bottom area.

## Safety
- No Z80 engine logic, matcher, topic data, memory map, or T81 loader/header was rewritten.
- File size remains 15437 bytes.
- This is a byte-level stability patch derived from the user's working v0.4 image. It has not yet been emulator-tested; please test the T81 in EightyOne.

## Test sequence
1. Boot and complete the date/time/name setup.
2. Enter several short questions and verify each line remains in its own row.
3. Enter `/HELP` and confirm all three help pages return to the prompt.
4. Enter `/TOPICS` and then another short question.
