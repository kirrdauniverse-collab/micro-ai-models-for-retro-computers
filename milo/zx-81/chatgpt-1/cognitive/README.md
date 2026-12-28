# MILO Cognitive Core v0.1

This is the first independent ChatGPT1 engine experiment. It does not include or call the Mistral/AI16 engine.

## Implemented source-level core

- Explicit Z80 entry point: `MILO_THINK`.
- Input/output buffer interface documented in the assembly header.
- Deterministic parsing of a small set of question forms.
- A tiny factual relation set for Sun, Earth, Moon, Mars, stars and planets.
- Relation verification examples: `IS SUN A STAR`, `IS EARTH A PLANET`, `IS MOON A PLANET`.
- Unknown questions receive an honest fallback rather than a fabricated fact.

## Important status

This is an **assembly source milestone, not a finished T81**. It has not yet been assembled, linked into a ZX81 memory image, or emulator-tested. The interface and routines need an assembler pass and Z80 execution tests before it can be integrated with a screen/editor.

## Next implementation stages

1. Assemble and test the core against a Z80 instruction-level harness.
2. Replace keyword-only matching with token parsing and a compact subject-relation-object fact table.
3. Add teach/store/query operations with a bounded RAM knowledge store.
4. Add ZX81 display adapter with 32-column word wrapping and separate user/model message prefixes.
5. Package a single-load T81 and validate its memory map and startup path.

The v0.5 image remains the separate known-good fallback and is not modified by this branch.
