# MILO v0.6 — Generative Creative Core

This branch starts the generative creative architecture on top of the verified MILO v0.5 stability base.

## Design rule

MILO must not store finished pictures, stories, or programs as the primary creative mechanism. It stores compact reusable templates, primitives, grammars and parameter tables, then generates variants from the user's request.

## DRAW

The drawing engine is scene based. A scene is a sequence of object instances.

Each instance has:
- object grammar
- size: SMALL / MIDDLE / BIG
- position: LEFT / CENTRE / RIGHT
- vertical position: UP / CENTRE / DOWN
- fill: FILLED / OUTLINE
- optional X/Y offset
- optional text label

Objects are composed from reusable primitives rather than stored bitmaps:
POINT, LINE, BOX, CIRCLE, TRIANGLE, ARC, FILL, TEXT.

Scenes may contain multiple objects. Objects can overlap, touch, or sit beside one another.

Target examples:
- GALAXY + PLANET + SPACESHIP in foreground
- HOUSE + YARD + SUN + TREE + CAR
- CASTLE + MOUNTAINS + MOON
- ROCKET + PLANETS + STARS

Initial object grammar catalogue:
HOUSE, CASTLE, TOWER, BRIDGE, TREE, FLOWER, BUSH, MOUNTAIN, CLOUD, SUN, MOON, STAR, PLANET, ROCKET, UFO, SPACESHIP, AIRPLANE, CAR, BUS, TRAIN, SHIP, BOAT, BIKE, MOTORBIKE, PERSON, ROBOT, ANIMAL, BIRD, FISH, DOG, CAT, HORSE, COW, FENCE, ROAD, RIVER, LAKE, DOOR, WINDOW, TABLE, CHAIR, BED, COMPUTER, TV, SATELLITE, ASTEROID, GALAXY.

The catalogue is deliberately grammar-based: many objects reuse the same primitive recipes.

## STORY

Story generation uses compact narrative frames rather than complete stories.

Frame:
OPENING -> SETTING -> CHARACTER -> GOAL -> PROBLEM -> EVENT -> DISCOVERY -> CONFLICT -> TWIST -> CLIMAX -> RESOLUTION -> ENDING

Genre profiles alter vocabulary, event choices and tone:
SCIENCE FICTION, HORROR, MYSTERY, ADVENTURE, COMEDY, FANTASY, DRAMA.

The generator should stream long stories instead of storing the whole result in RAM. Target: at least three screen pages of coherent output.

## PROGRAM

Program generation uses reusable code frames:
INPUT, OUTPUT, VARIABLE, CALCULATION, CONDITION, LOOP, COUNTER, ARRAY, MENU, SUBROUTINE, GRAPHICS, GAME.

The program module must support:
- creating a small program from a natural-language request
- choosing a suitable frame
- changing a named parameter or instruction
- making small requested modifications without regenerating unrelated parts

Target examples:
calculator, number guessing game, prime-number program, unit converter, counter, menu program, simple graphics program, astronomy calculator, small text game.

## GAME

Required games:
- GUESS / riddles
- NUMBER GUESSING
- TEXT ADVENTURE
- CHESS

The game layer should use the same compact parser/state concepts as the other creative modules.

## Stability rule

Do not rewrite the verified v0.5 Z80 engine wholesale. Add functionality in isolated layers and test one subsystem at a time. A working v0.5 remains the rollback point.

## v0.6 implementation order

1. Shared command/object parser.
2. DRAW primitive and scene representation.
3. Multi-object composition.
4. STORY frame generator.
5. PROGRAM frame + modification engine.
6. GAME state framework.
7. Integrate with the v0.5 chat renderer.
