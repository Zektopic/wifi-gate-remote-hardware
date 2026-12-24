# Design checklist, board v2.1, optocoupler version

Rules come from the "PCB design rules" guide. "Checked" says how each one was verified.

| Rule | This board | Checked |
|---|---|---|
| Electrical rule check clean | 0 errors, 0 warnings | KiCad 10.0.9, `erc.rpt` |
| Design rule check clean, nothing unconnected, board matches schematic | 0 violations, 0 unconnected, 0 mismatches, zones refilled | KiCad 10.0.9, `drc.rpt` |
| Pins match the firmware | Up 1, Down 4, Stop 10, active high, BOOT on 9 | Netlist against `main/Kconfig.projbuild` |
| Output wiring and interlock | All 8 combinations of the three drivers light only the right optocouplers, and Up with Down lights neither. No gate terminal touches the board's supply or ground | Script run on the netlist |
| Current through each optocoupler's light | 7.9 mA normally, 3.8 mA with the worst parts and a 4.5 V rail. The LTV-356T needs about 1 to 2 mA for a 2 mA load, the GAQY212GS 2 mA at most to switch on (its maker recommends 5 mA or more) | Calculated |
| Heat in the 220 ohm feed resistors | 100 mW on 4.7 V, 125 mW on a 5.25 V USB supply, in a 125 mW part, only while an output is on | Calculated. At its limit on a high USB supply |
| Output parts protected from spikes | SMF36CA across each pair, stands off 36 V, clamps at 58 V. The optocoupler is rated 80 V, the solid-state relay 60 V | Datasheets |
| Reversed or AC gate input | **Not safe with the LTV-356T:** rated 6 V in reverse. Printed + and - on both sides, and a warning in the README. **Depends on the user** | Datasheet |
| Rectifier, capacitor, fuse and link polarity | All 12 connections as intended | Script run on the netlist |
| Boot pins set on purpose | GPIO2 pulled up by 10 k. GPIO8 and 9 are left to the module. 100 k holds each relay off at reset | ESP32-C3 datasheet |
| Input voltage margin | 24 V AC: 33 V normal, 42 V worst. Diodes 100 V, C4 63 V, fuse 60 V, D6 stands off 43 V, LM2596HV 53 V or more. The plain LM2596 (40 V) is for DC only | Calculated |
| Input ripple on 24 V AC | 30.4 to 32.8 V at full load | Calculated |
| 5 V rail after D5 | About 4.7 V. If K2 is fitted it pulls in from 3.6 V. The SuperMini's regulator needs about 4.3 V at full load | Datasheets, not measured |
| No back-feed between USB and the gate supply | D5 blocks USB towards the LM2596. JP1 must be pulled to keep the gate's 5 V out of a computer. **Depends on the user**, because the SuperMini joins USB and 5V | Schematic |
| Reverse polarity, surge and fault current | D1 or the bridge, D6 with C4, 0.5 A resettable fuse | Schematic |
| Ground plane | Bottom copper under the logic and supply, short jumps only, stitched every 4 mm or so | By eye, plus the rule check |
| Antenna over the edge, 15 mm clear | It hangs over a notch, with no copper beside it. **Partly met:** the module's own pins, the nearest traces and one screw hole (12 mm) are closer than 15 mm | Layout |
| Switching supply away from the antenna | LM2596 module 20 mm from it, its input side 45 mm or more | Layout |
| Decoupling at the supply pins | 10 uF and 100 nF at 5V, 100 nF at 3V3. The module has its own as well | Layout |
| Relay coil clamped | 1N4148WS across K2's coil, fitted even when K2 is empty | Schematic |
| Track width for the current | Gate outputs 0.8 mm, supply 1.0 mm for 0.3 A, 5V 0.5 mm for about 0.4 A | Rule check |
| Space between gate wires and everything else, supply included | 2.0 mm at the tightest. The optocouplers are rated 3,750 V, the solid-state relays 2,500 V | Custom rule in `gate-remote.kicad_dru`, tested by tightening it |
| Fab limits (stay inside JLCPCB, PCBWay and OSH Park) | 0.25 mm tracks, 0.20 mm gaps, 0.6 / 0.3 mm vias, 0.5 mm to the edge | Rule check |
| Silkscreen 1.0 mm high, 0.15 mm lines or more, off the pads | Yes. Every part has its name on the board | Rule check |
| Mounting holes sized for the screw, head area clear | 4 x 2.2 mm for M2 | Layout |
| Hand-solderable | 0603 and larger, one side only, thermal spokes on ground pads | Layout |
| Gerber and drill files opened in a viewer | Outline closed, holes lined up, mask openings right | gerbv |
| LM2596 module hole positions | Slots cover four published drawings. **No real module measured** | Drawings compared |
| One footprint for two parts | LTV-356T and GAQY212GS share pin order (1 light +, 2 light -, 3 and 4 output) and 2.54 mm pitch. Pads reach from 2.15 to 4.15 mm off centre | Both datasheets. **No part laid on it** |
| Footprints checked against real parts | **Not done.** Needs a 1:1 print and your parts | |
| Second pair of eyes | **Not done** | |
