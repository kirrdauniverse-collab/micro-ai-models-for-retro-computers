# MILO v0.3 — ZX81 16K — ChatGPT-1 rewire

This branch is deliberately based on the known-good MILO v0.1 / AI16 runtime architecture.

## Rule

Keep the v0.2-GOOD-UI archive untouched. Do not copy its memory layout back into this branch.

v0.3 changes are intentionally small:
- retain the v0.1 engine, D-file renderer, matcher and one-file T81 layout;
- expand the English knowledge corpus;
- add short varied stories;
- add KIRRDA and creator identity;
- add topic-pack coverage for health, philosophy, learning, school, art, music, astronomy, programming, cars and motorcycles;
- add /time HH MM;
- add /remind N (1..5 minutes);
- retain the Q/A headers and thinking UI from the known-good line;
- use ZX81 inverse-0 (0x9C) for the requested email separator.

## Creator identity

The requested answer is:
"Magyarországon élő buszvezető, hobbi csillagász és programozó (safizx81@gmail.com), amatőr író (Alexander Steward írói néven)."

The source corpus encodes the '@' placeholder as ZX81 inverse 0 (0x9C).

## Testing order

1. HELLO
2. HELP
3. /topics
4. write a short story
5. who is Safar?
6. /time 19 42
7. what time is it?
8. /remind 1
9. ask about health / astronomy / KIRRDA
10. ask for a short ZX81 BASIC program

Build success is not runtime proof. The first target is a clean boot and normal chat behavior without touching the old UI experiment.
