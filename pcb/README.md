# Gate remote PCB v2.1, optocoupler version

A 48 x 82 mm board that carries an ESP32-C3 SuperMini, takes its power from the gate controller, and presses the controller's **Up / Stop / Down** inputs through three optocouplers. It runs the `wifi-gate-remote-esp-idf` firmware with its default pins.

> **One of two alternatives.** The other pull request uses Songle SRD-05VDC-SL-C relays. Both replace the Omron relays of v2.0. Merge one, not both.

![Front](docs/board-top.png) ![Back](docs/board-bottom.png) ![Angle](docs/board-angle.png)

> **Not built yet.** All electrical and design rule checks pass, but no board has been made or measured. Print `docs/assembly-1to1.pdf` at 100 % and lay your own SuperMini, LM2596 module, capacitor and terminals on it before you order.

## Is this version right for your gate?

An optocoupler is a tiny transistor switch, not a contact. Measure one input with a meter before you choose: red on the input, black on its COM, nothing pressed.

| You measure | This version |
|---|---|
| A steady DC voltage, 3 to 30 V, input and COM both known | Works as built |
| The controller wants a **normally closed** Stop | Fit the empty relay spot K2, see below |
| AC voltage on the inputs | Not with the LTV-356T. Fit GAQY212GS parts in the same three places |
| More than about 2 mA when you short the input to COM through the meter | Fit GAQY212GS as well |

> The current test counts as a button press, so the gate can move. Do it on the Stop input, or with everyone clear of the gate.

**What it can't do, with the LTV-356T fitted:**

- **It has a + and a -.** The input that sits at the higher voltage goes to the + terminal. Wired backwards on a 12 or 24 V input, the part can start conducting by itself, and the gate would see a button press. Check with a meter before you connect it.
- **DC only.** An AC input would be seen as pressed on every other half wave.
- **Small currents only.** Up to 2 mA it leaves about 0.4 V. At 6 mA it can leave up to 5 V, which many 24 V inputs still accept, but nothing guarantees it.
- **It can only close a pair.** It can't hold a pair closed with the power off.

### Two parts, one set of pads

| Part | LCSC | Price each on Dec 24 | For |
|---|---|---|---|
| LTV-356T-C optocoupler | C115452 | $0.08 at 5 pieces | DC inputs up to 2 mA. Fitted by default |
| GAQY212GS solid-state relay | C7435107 | $0.61 at 1 piece | AC or DC up to 0.5 A, either way round |

Both are 4-pin SOP with 2.54 mm pitch and the same pin order, so either goes on OK1, OK2 and OK3. Three optocouplers cost about $0.24 a board, plus $0.08 for the clamps D13, D23 and D33. The three Omron relays of v2.0 cost about $5.13.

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

| Supply | Can disappear for, average load | Worst case, Wi-Fi sending with two outputs on |
|---|---|---|
| 12 V DC | 27 ms | 8 ms |
| 24 V DC | 160 ms | 50 ms |
| 24 V AC | 165 ms | 50 ms |

These are the v2.0 figures. This version draws a little less. A longer dip restarts the SuperMini, and all three outputs let go when that happens.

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

- **Pressing:** easy. Against a 100 k pull-up the optocoupler pulls the input to within 0.2 V of COM.
- **Released:** the optocoupler leaks at most 0.1 uA at room temperature, its clamp at most 1 uA. On a 100 k pull-up that shifts the input by about 0.1 V. It grows when hot.
- **Noise on long wires:** a weakly held input can trigger by itself. Each channel has two empty positions for that.

| Part | Value | What it does |
|---|---|---|
| R41 (Up), R42 (Stop), R43 (Down) | 10 k for 24 V, 4.7 k for 12 V, 2.2 k for 5 V or 3.3 V | Holds the + terminal firmly at the level on the **BIAS** terminal |
| C41, C42, C43 | 10 nF 50 V | Swallows short spikes across the pair |

**BIAS** is joined to nothing on the board. When a press joins the input to COM (the usual kind), wire BIAS to the supply **that input uses**. Measure the open input first. If it reads 5 V, use a 5 V point, not the 24 V output.

When a press joins the input to + instead, the + supply goes to the + terminal and the input to the - terminal. R41 to R43 can't help there, because they sit on the + side. Use GAQY212GS parts, wire the input to the + terminal and BIAS to the controller's minus.

## Stop: normally open or normally closed

- **JP2 on NO** (as made): the optocoupler OK2 closes the pair while Stop is pressed.
- **JP2 on NC:** for controllers that want a contact which is **closed** until you press it. In the manuals checked, the FAAC E124 and 844 and the Centurion D5-Evo do. Solder an Omron G6K-2F-Y 4.5 V relay on K2, cut the thin bridge on JP2's NO side, then join the middle pad to NC. Stop now opens the pair while pressed. With the board unpowered the pair stays closed, so the gate keeps working. OK2 can stay fitted.

**Don't set JP2 to NC without K2.** The pair would be open all the time and the gate would not move.

No firmware change is needed for either.

## Connections

| Function | GPIO | Switch | J1 terminals |
|---|---|---|---|
| Up | 1 | OK1 | 1 UP+, 2 UP- |
| Stop | 10 | OK2, or K2 | 3 ST+, 4 ST- |
| Down | 4 | OK3 | 5 DN+, 6 DN- |
| Bias for R41 to R43 | | | 7 |
| Factory reset | 9 | the BOOT button on the SuperMini | |

- **Which is +:** with the usual kind of input, the input wire goes to + and COM to -.
- **Rating:** 30 V DC and 2 mA with the LTV-356T. **Never connect mains.**
- **Buttons:** they switch the drivers directly, so they work without Wi-Fi or firmware.
- **Interlock:** the Up optocoupler gets its current through the Down driver's circuit and the other way round. If both are asked for, neither lights. It holds even if the firmware crashes with both pins high. Stop is never blocked.
- **Lights:** each red light is in series with its optocoupler, so it shows that the output is really on.
- **Settings:** leave "Active-low relay board" off, or the outputs stay on when idle.

## Why a module and not an LM2596 on the board

| Choice | Reason |
|---|---|
| LM2596 module on header holes | Cheap, easy to replace, and the same holes take the HV version for AC. An on-board LM2596 would need the same area |
| Slotted holes, 39.9 x 17.6 mm apart | Four published drawings of the common 43 x 21 mm module give 39.5 to 40.0 by 17.3 to 17.8 mm. The slots accept 38.9 to 40.9 by 17.0 to 18.2 |
| Module far from the antenna | 20 mm at the closest, with the input side at the far end |
| 100 V diodes, 60 V fuse | Enough for 24 V AC at its highest |
| Drivers in the open at the top right | Every part has its name beside it |
| A surge clamp on every output | A relay contact shrugs off spikes from long wires and motors. An 80 V transistor doesn't, so D13, D23 and D33 clamp them at 58 V |
| Transistor-output optocoupler, not a cheaper-looking half-pitch one | LTV-217 and similar have 1.27 mm pitch. This pitch lets the solid-state relay share the pads |

## Building one

1. Solder the small parts, including R10, C2 and C3 under the SuperMini.
2. OK1 to OK3, with the dot at the small triangle. Leave K2 empty unless you need a normally closed Stop. Then buttons and terminals.
3. Supply parts from the table above. C4's + is on the left.
4. LM2596 module, then set 5.1 V as above.
5. SuperMini last, antenna over the notch, USB to the right. Compare its pin names with the ones on the board.
6. JP1 cap on. Press each button and check the terminals before you connect the gate's inputs: meter on diode test, red on + and black on -. It should read about 0.1 to 0.7 V while pressed and open when released.

A USB plug lies over the parts at the top right. They are all under 1.3 mm high.

Use a nylon screw or a plastic peg in the hole at the left of the SuperMini, because it is close to the antenna.

## Files

| Path | What |
|---|---|
| `gate-remote.kicad_pro` | KiCad 10 project: schematic, board, rules |
| `docs/firmware-handover.md` | For whoever works on the firmware |
| `docs/schematic.pdf` | Schematic |
| `docs/assembly.png`, `docs/assembly-1to1.pdf` | Which part goes where, and the fit check |
| `docs/mechanical.md` | Sizes for the case. The one in [`../enclosure/`](../enclosure/README.md) fits, and so does a v2.0 case |
| `docs/gate-remote.step` | 3D model for the case |
| `docs/erc.rpt`, `docs/drc.rpt` | Check results |
| `docs/design-checklist.md` | How the board meets the PCB design rules |
| `fab/gate-remote-v2.1-opto-gerbers.zip` | Gerber and drill files, 2 layers, 1.6 mm, 1 oz |
| `fab/bom-jlcpcb.csv`, `fab/positions-jlcpcb.csv` | For machine assembly of the small parts. Check part rotation in the fab's preview |
| `fab/bom-hand-soldered.csv` | Everything you fit by hand, with the choices for each supply |
