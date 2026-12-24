# Gate remote PCB v2.1, Songle relay version

A 48 x 96.5 mm board that carries an ESP32-C3 SuperMini, takes its power from the gate controller, and presses the controller's **Up / Stop / Down** inputs through three Songle SRD-05VDC-SL-C relays. It runs the `wifi-gate-remote-esp-idf` firmware with its default pins.

> **One of two alternatives.** The other pull request uses optocouplers. Both replace the Omron relays of v2.0. Merge one, not both.

![Front](docs/board-top.png) ![Back](docs/board-bottom.png) ![Angle](docs/board-angle.png)

> **Not built yet.** All electrical and design rule checks pass, but no board has been made or measured. Print `docs/assembly-1to1.pdf` at 100 % and lay your own SuperMini, LM2596 module, capacitor and terminals on it before you order.

## Is this version right for your gate?

**What it does well:** the relay contacts work with AC or DC inputs, either way round, and with a normally open or normally closed Stop. No extra parts are needed for either Stop type.

**What it can't promise:**

- **Very weak inputs.** These are power relays with silver cadmium oxide contacts. Their datasheet gives no minimum current. Contacts like these can turn unreliable over the years at a few milliamps, because nothing burns the oxide film off. The Omron relays of v2.0 are rated down to 10 uA. See "Gate inputs with weak pull-ups" for what helps.
- **Opening a welded contact.** The Up and Down interlock works on the coils. If a contact ever welds shut, it can't open it.
- **The v2.0 case doesn't fit.** The board is 14.5 mm longer and the buttons moved. Print the case in [`../enclosure/`](../enclosure/README.md), which is made for this board.

| | Songle SRD-05VDC-SL-C | Omron G6K-2F-Y (v2.0) |
|---|---|---|
| Price each, LCSC, Dec 24 | $0.44 at 1, $0.30 at 30 | $1.71 at 1 |
| Three on a board | $1.33, or $0.89 when you buy 30 | $5.13 |
| Coil | 71 mA | 23 mA |
| Size | 19.2 x 15.6 x 15.8 mm | 10 x 6.5 x 5.6 mm |

**The relay's label says 10 A 250 V AC. This board does not.** Its tracks and spacing are for low-voltage button inputs only.

## What to fit for your gate's supply

| | 12 V DC or 24 V DC | 24 V AC |
|---|---|---|
| D1 | SS210 | SS210 |
| D2, D3 | empty | SS210 |
| D4 | a wire link across the two pads | SS210 |
| C4 (10 mm round, 5 mm pitch) | 470 uF 35 V | 220 uF 63 V |
| U2 | LM2596 module | **LM2596HV** module |
| J2 wiring | + and - as printed | either way round |

The same table is printed on the board. D1 to D4 are left empty by the assembly files, so you choose by hand.

- **Why AC needs the HV module:** 24 V AC peaks at 34 V, and about 42 V when the mains is high and the transformer is lightly loaded. The LM2596 is specified to 40 V, and its modules are sold for 35 to 40 V. HV modules are sold for 53 to 60 V.
- **Measure first.** If a "24 V DC" output reads above 30 V, it is probably unsmoothed. Use the AC parts, which also work on DC.
- **Fitting all four diodes on DC works too.** You lose another 0.4 V and the wires can then go either way round.
- **Mistakes that are safe:** DC wired backwards on the DC build does nothing, because D1 blocks it. D4's link and its diode share the same two pads, so they can't both be fitted.
- **Mistake that isn't:** a DC build on 24 V AC. The capacitor and module are both under-rated for it.

### Power path

J2, 0.5 A resettable fuse (F1), diodes, C4 with a surge clamp (D6), LM2596 module set to 5.3 V, link JP1, diode D5, then the SuperMini's 5V pin (about 4.9 V).

C4 rides through dips while the motor starts. Calculated, not measured:

| Supply | Can disappear for, average load | Worst case, Wi-Fi sending with two relays on |
|---|---|---|
| 12 V DC | 26 ms | 7 ms |
| 24 V DC | 155 ms | 41 ms |
| 24 V AC | 160 ms | 41 ms |

A longer dip restarts the SuperMini. All three relays let go when that happens.

## Setting the LM2596 to 5.3 V

Do this **before** the SuperMini is fitted. A new module can put out 20 V.

It is 5.3 V here, not the 5.1 V of v2.0. The relays need up to 3.75 V to pull in when cold and about 4.5 V with a 70 C coil, and D5 takes 0.3 to 0.45 V on the way.

1. Leave the cap off JP1.
2. Fit the module, matching its printed IN+, IN-, OUT+ and OUT- to the board. Terminal positions are the same on the drawings I compared, but check yours.
3. Power J2.
4. Measure between JP1 pin 1 (the square pad, next to the SuperMini) and G. Turn the blue trimmer until it reads 5.2 to 5.4 V. It can take many turns.
5. Switch off, fit the SuperMini, put the cap on JP1.

Put a drop of nail varnish on the trimmer so it can't drift.

## USB and gate power together

The SuperMini joins its USB 5 V straight to the 5V pin, so the board can't tell them apart.

- **Before plugging in USB, pull the JP1 cap.** USB then runs the board alone. With the cap on, D5 still stops USB feeding back into the LM2596, but the gate's 5 V could reach your computer.
- **On a 24 V AC supply, unplug J2 as well.** After a rectifier, the board's ground is not either supply wire. An earthed computer could short one diode through its USB ground.
- After the first flash, update over Wi-Fi and leave USB alone.

## Gate inputs with weak pull-ups

The relays are plain metal contacts, connected to nothing else on this board. A closed contact pulls even a very weak input all the way to COM, and an open one doesn't leak.

The doubt is the contact itself at tiny currents, as described at the top. Three things help, and each channel has the empty positions for them:

| Part | Value | What it does |
|---|---|---|
| R41 (Up), R42 (Stop), R43 (Down) | 5.6 k for 24 V, 2.7 k for 12 V, 1 k for 5 V or 3.3 V | Holds the input firmly at the level on the **BIAS** terminal, and sends about 3 to 5 mA through the contact |
| C41, C42, C43 | 10 nF 50 V | Swallows short spikes, and gives the contact a small pulse each time it closes |

Use 0805 parts rated 0.125 W for R41 to R43. 5.6 k on 24 V turns 0.1 W into heat while pressed.

**BIAS** is joined to nothing on the board. Wire it to the gate controller itself:

- Pressing joins the input to COM (the usual kind): BIAS goes to the supply **that input uses**. Measure the open input first. If it reads 5 V, use a 5 V point, not the 24 V output.
- Pressing joins the input to +: BIAS goes to the controller's minus.

On AC inputs leave all six empty.

If your inputs are weak and you want to be sure, v2.0 with the Omron relays or the optocoupler version is the better choice.

## Stop: normally open or normally closed

Many controllers want a Stop contact that is **closed** until you press it. In the manuals checked, the FAAC E124 and 844 and the Centurion D5-Evo do. The Nice MC824L accepts either kind.

- **JP2 on NO** (as made): Stop closes the pair while pressed.
- **JP2 on NC:** cut the thin bridge on the NO side, then solder the middle pad to NC. Stop now opens the pair while pressed. With the board unpowered the pair stays closed, so the gate keeps working.

No firmware change is needed for either.

## Connections

| Function | GPIO | Relay | J1 terminals |
|---|---|---|---|
| Up | 1 | K1 | 1 input, 2 COM |
| Stop | 10 | K2 | 3 input, 4 COM |
| Down | 4 | K3 | 5 input, 6 COM |
| Bias for R41 to R43 | | | 7 |
| Factory reset | 9 | the BOOT button on the SuperMini | |

- **Rating:** 30 V DC and 1 A at most. **Never connect mains.**
- **Buttons:** they switch the relay drivers directly, so they work without Wi-Fi or firmware.
- **Interlock:** transistors Q4 and Q5 hold the Up and Down drivers off while both are asked for, so neither relay pulls in. It works without firmware. Stop is never blocked.
- **Settings:** leave "Active-low relay board" off, or all three relays stay on.

## Why a module and not an LM2596 on the board

| Choice | Reason |
|---|---|
| LM2596 module on header holes | Cheap, easy to replace, and the same holes take the HV version for AC. An on-board LM2596 would need the same area |
| Slotted holes, 39.9 x 17.6 mm apart | Four published drawings of the common 43 x 21 mm module give 39.5 to 40.0 by 17.3 to 17.8 mm. The slots accept 38.9 to 40.9 by 17.0 to 18.2 |
| Module far from the antenna | 20 mm at the closest, with the input side at the far end |
| 100 V diodes, 60 V fuse | Enough for 24 V AC at its highest |
| Drivers in the open at the top right | Every part has its name beside it |
| 96.5 mm long | Three of these relays need 60 mm in a row. The board stays under 100 mm, the size limit for the cheapest price at many board makers |
| Interlock on the coils, not the contacts | v2.0 used the second contact set of each relay for it. These relays have only one set |

## Building one

1. Solder the small parts, including R10, C2 and C3 under the SuperMini.
2. Buttons, relays, terminals. The relays only fit one way.
3. Supply parts from the table above. C4's + is on the left.
4. LM2596 module, then set 5.3 V as above.
5. SuperMini last, antenna over the notch, USB to the right. Compare its pin names with the ones on the board.
6. JP1 cap on. Press each button and check the terminals with a meter before you connect the gate's inputs.

A USB plug lies over the parts at the top right. They are all under 1.3 mm high.

Use a nylon screw or a plastic peg in the hole at the left of the SuperMini, because it is close to the antenna.

## Files

| Path | What |
|---|---|
| `gate-remote.kicad_pro` | KiCad 10 project: schematic, board, rules |
| `docs/firmware-handover.md` | For whoever works on the firmware |
| `docs/schematic.pdf` | Schematic |
| `docs/assembly.png`, `docs/assembly-1to1.pdf` | Which part goes where, and the fit check |
| `docs/mechanical.md` | Sizes for the case, and what moved since v2.0 |
| `docs/gate-remote.step` | 3D model for the case |
| `docs/erc.rpt`, `docs/drc.rpt` | Check results |
| `docs/design-checklist.md` | How the board meets the PCB design rules |
| `fab/gate-remote-v2.1-songle-gerbers.zip` | Gerber and drill files, 2 layers, 1.6 mm, 1 oz |
| `fab/bom-jlcpcb.csv`, `fab/positions-jlcpcb.csv` | For machine assembly of the small parts. Check part rotation in the fab's preview |
| `fab/bom-hand-soldered.csv` | Everything you fit by hand, with the choices for each supply |
