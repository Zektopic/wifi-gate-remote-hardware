# Gate remote PCB v2.1, optocoupler version: mechanical notes (Dec 24)

**The v2.0 case fits without any change.** Outline, holes, buttons, lights, USB, terminals, the 5 V link, the LM2596 module and C4 are all where v2.0 has them. Only the relay area changed, and everything in it is lower. These numbers match the finished layout and `gate-remote.step` (0 design rule errors).

Origin: top-left corner of the board outline, seen from the parts side. X goes right, Y goes DOWN, millimetres. Heights (Z) are above the TOP face of the PCB. In the STEP file X is the same, Y is negative, and Z = 0 is the BOTTOM face, so add 1.6 to the heights here.

| Item | Final value |
|---|---|
| Outline | 48.0 x 82.0, corner radius 3.0, 1.6 thick |
| Antenna notch | left edge, X 0 to 5.0, Y 4.3 to 15.3 (inner radii 1.5, outer 1.2), unchanged |
| Mounting holes | 4 x 2.2 mm (M2), centres (2.8, 21.9) (45.2, 2.8) (2.8, 62.7) (45.5, 64.4). Heads or bosses up to 4.2 mm. Plastic peg or nylon screw at (2.8, 21.9), near the antenna |
| Buttons | 6x6 mm through-hole, total height 9.5, plunger 3.5 dia, travel 0.25 |
| UP / STOP / DOWN button centres | (5.0, 29.3) (5.0, 42.3) (5.0, 55.3), unchanged |
| UP / STOP / DOWN lights (0603) | (6.85, 21.5) (6.05, 35.85) (6.05, 48.85), height 0.8 |
| Factory reset | the BOOT button on the SuperMini, position differs between makers |
| SuperMini | X -1.35 to 21.35, Y 0.8 to 18.8, Z 2.5 to 3.7, USB socket top at Z 6.9. Unchanged |
| Antenna | left end of the SuperMini, 1.35 past X = 0. No metal or wires within 15 mm |
| USB-C | mouth at X 22.65, centre Y 9.8, centre Z 5.3, faces RIGHT (+X). The board now runs on under the plug to X 48. Keep X 22.7 to 48, Y 3.5 to 16.1, Z 1.6 to 9 free, and open the right wall there (12.5 x 7). A plug body about 25 mm long ends near the wall, so allow the cable's strain relief to enter too |
| Parts under the USB plug | up to Z 1.3 |
| LM2596 module | X 25.55 to 46.85, Y 17.6 to 61.2 on 2.5 mm headers. Its board is at Z 2.5 to 4.1, its tallest parts reach Z 16.5. It gives off up to about 0.7 W: put vents above and beside it |
| LM2596 trimmer | roughly (30.8, 43), up to Z 14, screw on top or on the side depending on maker. Set before closing the case, no hole needed |
| 5 V link JP1 | 2-pin header at (22.4, 21.3) and (22.4, 23.84), top of the cap at about Z 9. Must be reachable before USB is plugged in: a small door, or say that the case has to be opened |
| Input capacitor C4 | round, 10.5 max, centre (41.2, 75.3), 16 mm tall, allow Z 18. **Tallest part** |
| Gate terminals J1 | 7-way 3.5 mm, body X 1.5 to 26.0, Y 72.75 to 80.35, Z 9.2. Wires enter from the BOTTOM edge (+Y), screws from the top. Left to right: UP, COM, STOP, COM, DOWN, COM, BIAS. Screw centres X 3.25 to 24.25, step 3.5 |
| Supply terminals J2 | 2-way 3.5 mm, body X 27.45 to 34.45, same Y and Z. + at X 29.2, - at X 32.7 |
| Optocouplers OK1 to OK3 | 4.4 x 3.6 (8.3 with pins), height 2.2, centres (14.6, 29.3) (14.6, 50.2) (14.6, 56.4). v2.0 had 5.6 mm relays here |
| K2, only if a normally closed Stop is needed | 10 x 6.5, height 5.6, centre (14.2, 42.3), the same place as v2.0's Stop relay |
| Clamps D13, D23, D33 | centres (17.2, 33.0) (17.2, 35.7) (17.2, 60.3), height 1.2 |
| Diodes D1 to D4, fuse F1 | X 25 to 43, Y 63 to 70, up to Z 2.4 |
| Below the board | through-hole pins stick out up to 3 mm |

Not measured on real parts: the SuperMini and the LM2596 module both vary by maker. Keep about 0.5 mm of slack around the SuperMini and 1 mm around the LM2596 module, whose board can be up to 44.3 x 22 mm.
