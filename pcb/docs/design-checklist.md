# Design checklist, board v2.1, Songle relay version

Rules come from the "PCB design rules" guide. "Checked" says how each one was verified.

| Rule | This board | Checked |
|---|---|---|
| Electrical rule check clean | 0 errors, 0 warnings | KiCad 10.0.9, `erc.rpt` |
| Design rule check clean, nothing unconnected, board matches schematic | 0 violations, 0 unconnected, 0 mismatches, zones refilled | KiCad 10.0.9, `drc.rpt` |
| Pins match the firmware | Up 1, Down 4, Stop 10, active high, BOOT on 9 | Netlist against `main/Kconfig.projbuild` |
| Interlock | All 27 combinations of web and button presses drive the right coils. Up with Down drives neither | Script run on the netlist, with the weakest and strongest transistors in the datasheet |
| Relay contacts and Stop jumper | All 16 combinations of relays and JP2 close only the right pairs. No gate contact touches the board's supply or ground | Script run on the netlist |
| Relay pin order | Common, coil, normally open and normally closed agree between KiCad's SRD footprint and LCSC's drawing for this exact part | Drawings compared. **No relay laid on it** |
| Contacts at tiny currents | **Not covered by the datasheet.** No minimum load is given | Datasheet |
| Rectifier, capacitor, fuse and link polarity | All 12 connections as intended | Script run on the netlist |
| Boot pins set on purpose | GPIO2 pulled up by 10 k. GPIO8 and 9 are left to the module. 100 k holds each relay off at reset | ESP32-C3 datasheet |
| Input voltage margin | 24 V AC: 33 V normal, 42 V worst. Diodes 100 V, C4 63 V, fuse 60 V, D6 stands off 43 V, LM2596HV 53 V or more. The plain LM2596 (40 V) is for DC only | Calculated |
| Input ripple on 24 V AC | 29.9 to 32.8 V at full load | Calculated |
| 5 V rail after D5 | About 4.9 V with the module at 5.3 V. The relays pull in from 3.75 V cold, about 4.5 V with a 70 C coil, and the SuperMini's regulator needs about 4.3 V at full load | Datasheets, not measured |
| No back-feed between USB and the gate supply | D5 blocks USB towards the LM2596. JP1 must be pulled to keep the gate's 5 V out of a computer. **Depends on the user**, because the SuperMini joins USB and 5V | Schematic |
| Reverse polarity, surge and fault current | D1 or the bridge, D6 with C4, 0.5 A resettable fuse | Schematic |
| Ground plane | Bottom copper under the logic and supply, short jumps only, stitched every 4 mm or so | By eye, plus the rule check |
| Antenna over the edge, 15 mm clear | It hangs over a notch, with no copper beside it. **Partly met:** the module's own pins, the nearest traces and one screw hole (12 mm) are closer than 15 mm | Layout |
| Switching supply away from the antenna | LM2596 module 20 mm from it, its input side 45 mm or more | Layout |
| Decoupling at the supply pins | 10 uF and 100 nF at 5V, 100 nF at 3V3. The module has its own as well | Layout |
| Relay coils clamped | 1N4148WS across each coil | Schematic |
| Track width for the current | Gate contacts 0.6 mm for 1 A, supply 1.0 mm for 0.4 A, 5V 0.5 mm for about 0.5 A, coils 0.4 mm for 71 mA | Rule check |
| Space between gate wires and everything else, supply included | 2.0 mm at the tightest. The relays are rated 1,500 V AC coil to contact | Custom rule in `gate-remote.kicad_dru`, tested by tightening it |
| Fab limits (stay inside JLCPCB, PCBWay and OSH Park) | 0.25 mm tracks, 0.20 mm gaps, 0.6 / 0.3 mm vias, 0.5 mm to the edge | Rule check |
| Silkscreen 1.0 mm high, 0.15 mm lines or more, off the pads | Yes. Every part has its name on the board | Rule check |
| Mounting holes sized for the screw, head area clear | 4 x 2.2 mm for M2 | Layout |
| Hand-solderable | 0603 and larger, one side only, thermal spokes on ground pads | Layout |
| Gerber and drill files opened in a viewer | Outline closed, holes lined up, mask openings right | gerbv |
| LM2596 module hole positions | Slots cover four published drawings. **No real module measured** | Drawings compared |
| Footprints checked against real parts | **Not done.** Needs a 1:1 print and your parts | |
| Second pair of eyes | **Not done** | |
