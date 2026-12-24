# Gate remote PCB v2.1, Songle relay version: mechanical notes (Dec 24)

**The v2.0 case does not fit.** The board is 14.5 mm longer, the buttons and lights moved, and three 16 mm tall relays stand next to the buttons. These numbers match the finished layout and `gate-remote.step` (0 design rule errors).

Origin: top-left corner of the board outline, seen from the parts side. X goes right, Y goes DOWN, millimetres. Heights (Z) are above the TOP face of the PCB. In the STEP file X is the same, Y is negative, and Z = 0 is the BOTTOM face, so add 1.6 to the heights here.

## What moved since v2.0

| Item | v2.0 | This version |
|---|---|---|
| Outline | 48 x 82 | **48 x 96.5** |
| Button centres, Y | 29.3, 42.3, 55.3 | **33.8, 54.0, 74.2** (X still 5.0) |
| Lights | (6.85, 21.5) (6.05, 35.85) (6.05, 48.85) | **(6.05, 25.4) (6.05, 45.6) (6.05, 65.8)** |
| Bottom left hole | (2.8, 62.7) | **(2.9, 83.56)** |
| Relays | 5.6 tall | **15.8 tall**, and much larger |
| Terminals, supply terminals, C4 | along the bottom edge | the same X, **14.5 lower** (C4 14.4) |
| JP1 link | (22.4, 21.3) and (22.4, 23.84) | **(20.8, 21.1) and (23.34, 21.1)** |
| LM2596 module | X 25.55 to 46.85 | **0.3 further right** |

Unchanged: the SuperMini, its antenna notch and USB opening, the holes at (2.8, 21.9), (45.2, 2.8) and (45.5, 64.4).

## All numbers

| Item | Value |
|---|---|
| Outline | 48.0 x 96.5, corner radius 3.0, 1.6 thick |
| Antenna notch | left edge, X 0 to 5.0, Y 4.3 to 15.3 (inner radii 1.5, outer 1.2) |
| Mounting holes | 4 x 2.2 mm (M2), centres (2.8, 21.9) (45.2, 2.8) (2.9, 83.56) (45.5, 64.4). Heads or bosses up to 4.2 mm. Plastic peg or nylon screw at (2.8, 21.9), near the antenna |
| Buttons | 6x6 mm through-hole, total height 9.5, plunger 3.5 dia, travel 0.25. They sit 6 mm below the relay tops, so the case needs long plungers |
| UP / STOP / DOWN button centres | (5.0, 33.8) (5.0, 54.0) (5.0, 74.2) |
| UP / STOP / DOWN lights (0603) | (6.05, 25.4) (6.05, 45.6) (6.05, 65.8), height 0.8. The relay wall starts at X 9, so light the lid through a short tube |
| Relays K1 to K3 | 15.6 wide, 19.2 long, 15.8 tall, X 9.0 to 24.7. Y 24.7 to 44.5, 44.9 to 64.7, 65.1 to 84.9 |
| Factory reset | the BOOT button on the SuperMini, position differs between makers |
| SuperMini | X -1.35 to 21.35, Y 0.8 to 18.8, Z 2.5 to 3.7, USB socket top at Z 6.9 |
| Antenna | left end of the SuperMini, 1.35 past X = 0. No metal or wires within 15 mm |
| USB-C | mouth at X 22.65, centre Y 9.8, centre Z 5.3, faces RIGHT (+X). Keep X 22.7 to 48, Y 3.5 to 16.1, Z 1.6 to 9 free |
| LM2596 module | X 25.85 to 47.15, Y 17.6 to 61.2 on 2.5 mm headers. Its board is at Z 2.5 to 4.1, its tallest parts reach Z 16.5. Up to about 1 W of heat: vents above and beside it |
| 5 V link JP1 | 2-pin header at (20.8, 21.1) and (23.34, 21.1), top of the cap at about Z 9 |
| Input capacitor C4 | round, 10.5 max, centre (41.2, 89.7), 16 mm tall, allow Z 18. **Tallest part** |
| Gate terminals J1 | 7-way 3.5 mm, body X 1.5 to 26.0, Y 87.25 to 94.85, Z 9.2. Wires enter from the BOTTOM edge (+Y), screws from the top. Left to right: UP, COM, STOP, COM, DOWN, COM, BIAS. Screw centres X 3.25 to 24.25, step 3.5 |
| Supply terminals J2 | 2-way 3.5 mm, body X 27.45 to 34.45, same Y and Z. + at X 29.2, - at X 32.7 |
| Diodes D1 to D4 | X 27 to 42, Y 63 to 70, up to Z 2.4 |
| Fuse F1 | centre (44.3, 77.6), up to Z 2 |
| Below the board | through-hole pins stick out up to 3.5 mm |

Not measured on real parts: the SuperMini, the LM2596 module and the relays vary by maker. Keep about 0.5 mm of slack around the SuperMini, 0.5 mm around the relays and 1 mm around the LM2596 module, whose board can be up to 44.3 x 22 mm.
