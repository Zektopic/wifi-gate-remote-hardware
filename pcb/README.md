# Gate remote PCB v2.0

A 48 x 82 mm board that carries an ESP32-C3 SuperMini, takes its power from the gate controller, and presses the controller's **Up / Stop / Down** inputs through three small relays. It runs the `wifi-gate-remote-esp-idf` firmware with its default pins.

![Front](docs/board-top.png) ![Back](docs/board-bottom.png) ![Angle](docs/board-angle.png)

> **Not built yet.** All electrical and design rule checks pass, but no board has been made or measured. Print `docs/assembly-1to1.pdf` at 100 % and lay your own SuperMini, LM2596 module, capacitor and terminals on it before you order.

**v2.0 replaces v1.0.** New: power from the gate through an LM2596 module, optional rectifier for AC, a Stop contact that can be normally open or normally closed, optional resistor positions for weak gate inputs, and much more printed on the board. The v1.0 case does not fit.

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

J2, 0.5 A resettable fuse (F1), diodes, C4 with a surge clamp (D6), LM2596 module set to 5.1 V, link JP1, diode D5, then the SuperMini's 5V pin (about 4.7 V).

C4 rides through dips while the motor starts. Calculated, not measured:

| Supply | Can disappear for, average load | Worst case, Wi-Fi sending with two relays on |
|---|---|---|
| 12 V DC | 27 ms | 8 ms |
| 24 V DC | 160 ms | 50 ms |
| 24 V AC | 165 ms | 50 ms |

A longer dip restarts the SuperMini. All three relays let go when that happens.

## Setting the LM2596 to 5.1 V

Do this **before** the SuperMini is fitted. A new module can put out 20 V.

1. Leave the cap off JP1.
2. Fit the module, matching its printed IN+, IN-, OUT+ and OUT- to the board. Terminal positions are the same on the drawings I compared, but check yours.
3. Power J2.
4. Measure between JP1 pin 1 (the square pad, next to the SuperMini) and G. Turn the blue trimmer until it reads 5.0 to 5.2 V. It can take many turns.
5. Switch off, fit the SuperMini, put the cap on JP1.

Put a drop of nail varnish on the trimmer so it can't drift.

## USB and gate power together

The SuperMini joins its USB 5 V straight to the 5V pin, so the board can't tell them apart.

- **Before plugging in USB, pull the JP1 cap.** USB then runs the board alone. With the cap on, D5 still stops USB feeding back into the LM2596, but the gate's 5 V could reach your computer.
- **On a 24 V AC supply, unplug J2 as well.** After a rectifier, the board's ground is not either supply wire. An earthed computer could short one diode through its USB ground.
- After the first flash, update over Wi-Fi and leave USB alone.

## Gate inputs with weak pull-ups

The relays are plain metal contacts, connected to nothing else on this board. That already solves most of the worry:

- **Pressing is easier with a weak pull-up, not harder.** A closed contact is under 0.1 ohm. Against a 100 k pull-up it pulls the input to within microvolts of COM. The same contact works for inputs that switch to COM and for inputs that switch to +.
- **The contact works at tiny currents.** The relay maker rates it down to 10 uA at 10 mV. A 3.3 V input with a 100 k pull-up gives 33 uA.
- **The weak spot is the released state.** On long wires near a motor, a weakly held input can pick up noise and trigger by itself. An open relay contact doesn't leak, so it doesn't make this worse, but it can't hold the input either.

For that case each channel has two empty positions:

| Part | Value | What it does |
|---|---|---|
| R41 (Up), R42 (Stop), R43 (Down) | 10 k for 24 V, 4.7 k for 12 V, 2.2 k for 5 V or 3.3 V | Holds the input firmly at the level on the **BIAS** terminal |
| C41, C42, C43 | 10 nF 50 V | Swallows short spikes across the contact |

**BIAS** is joined to nothing on the board. Wire it to the gate controller itself:

- Pressing joins the input to COM (the usual kind): BIAS goes to the supply **that input uses**. Measure the open input first. If it reads 5 V, use a 5 V point, not the 24 V output.
- Pressing joins the input to +: BIAS goes to the controller's minus.

Fit them only if the gate moves by itself or a long cable picks up noise.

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
- **Interlock:** Up and Down pass through each other's normally closed contact. If both relays pull in, neither closes. Stop is never blocked.
- **Settings:** leave "Active-low relay board" off, or all three relays stay on.

## Why a module and not an LM2596 on the board

| Choice | Reason |
|---|---|
| LM2596 module on header holes | Cheap, easy to replace, and the same holes take the HV version for AC. An on-board LM2596 would need the same area |
| Slotted holes, 39.9 x 17.6 mm apart | Four published drawings of the common 43 x 21 mm module give 39.5 to 40.0 by 17.3 to 17.8 mm. The slots accept 38.9 to 40.9 by 17.0 to 18.2 |
| Module far from the antenna | 20 mm at the closest, with the input side at the far end |
| 100 V diodes, 60 V fuse | Enough for 24 V AC at its highest |
| Drivers in the open at the top right | Every part has its name beside it. In v1.0 fourteen didn't |

## Building one

1. Solder the small parts, including R10, C2 and C3 under the SuperMini.
2. Relays, with the bar on the body to the left, then buttons and terminals.
3. Supply parts from the table above. C4's + is on the left.
4. LM2596 module, then set 5.1 V as above.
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
| `docs/gate-remote.step` | 3D model for the case |
| `docs/erc.rpt`, `docs/drc.rpt` | Check results |
| `docs/design-checklist.md` | How the board meets the PCB design rules |
| `fab/gate-remote-v2.0-gerbers.zip` | Gerber and drill files, 2 layers, 1.6 mm, 1 oz |
| `fab/bom-jlcpcb.csv`, `fab/positions-jlcpcb.csv` | For machine assembly of the small parts. Check part rotation in the fab's preview |
| `fab/bom-hand-soldered.csv` | Everything you fit by hand, with the choices for each supply |
