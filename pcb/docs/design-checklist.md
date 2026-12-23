# Design checklist, board v1.0

Rules come from the "PCB design rules" guide. "Checked" says how each one was verified.

| Rule | This board | Checked |
|---|---|---|
| Electrical rule check clean | 0 errors, 0 warnings | KiCad 10.0.9, `erc.rpt` |
| Design rule check clean, nothing unconnected, board matches schematic | 0 violations, 0 unconnected, 0 mismatches, zones refilled | KiCad 10.0.9, `drc.rpt` |
| Pins match the firmware | Up 1, Down 4, Stop 10, active high, BOOT on 9 | Netlist against `main/Kconfig.projbuild` |
| Relay wiring and interlock | All 8 relay combinations close only the right pairs. Up and Down together close neither | Script run on the netlist |
| Boot pins set on purpose | GPIO2 pulled up by 10 k. GPIO8 and 9 are left to the module. GPIO1, 4 and 10 have no pull-up at reset, and 100 k holds each relay off | ESP32-C3 datasheet |
| One nearly unbroken ground plane | Bottom copper on the logic side, short jumps only, stitched every 3 mm or so | By eye, plus the rule check |
| Antenna over the edge, 15 mm clear | It hangs over a notch, with no copper beside it. **Partly met:** the module's own pins, the nearest traces and one screw hole (12 mm) are closer than 15 mm on any board this size | Layout |
| Decoupling at the supply pins | 10 uF and 100 nF at 5V, 100 nF at 3V3, 2 to 5 mm from the pins. The module has its own as well | Layout |
| Relay coils clamped | 1N4148WS across each coil | Schematic |
| Track width for the current | Gate contacts 0.8 mm for 1 A (0.3 needed), 5V 0.5 mm for about 0.1 A | Rule check |
| Space between gate wires and logic | 2.05 mm at the tightest. The relays are rated 1,500 V AC coil to contact | Custom rule in `gate-remote.kicad_dru` |
| Protect every wire that leaves the box | The gate wires reach only relay contacts. USB protection is whatever the SuperMini has. **No surge parts are fitted** | Schematic |
| Fab limits (stay inside JLCPCB, PCBWay and OSH Park) | 0.25 mm tracks, 0.20 mm gaps, 0.6 / 0.3 mm vias, 0.5 mm to the edge | Rule check |
| Silkscreen 1.0 mm high, 0.15 mm lines or more | Yes, with a border, icons, pin names, ratings, version and date | Rule check |
| Mounting holes sized for the screw, head area clear | 4 x 2.2 mm for M2, 4.2 mm kept clear | Layout |
| Hand-solderable | 0603 and larger, one side only, thermal spokes on ground pads | Layout |
| Gerber and drill files opened in a viewer | Outline closed, holes lined up, mask openings right | gerbv |
| Relay land pattern and coil polarity | Matches the supplier's drawing: coil + on pin 1, normally closed next to the coil | LCSC drawing for C397193 |
| Footprints checked against real parts | **Not done.** Needs a 1:1 print and your parts | |
| Second pair of eyes | **Not done** | |

The guide also asks for 5 mm between ceramic capacitors and the board edge. **Partly met:** C1, C2, C3 and C21 have it, C31 is at 4.7 mm and C11 is 1.3 mm from the antenna notch. The notch is routed, not snapped, so there is no break line to bend it.
