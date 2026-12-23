# Gate remote PCB v1.0

A 24 x 75 mm board that carries an ESP32-C3 SuperMini and presses a gate controller's **Up / Stop / Down** buttons through three small relays. It runs the `wifi-gate-remote-esp-idf` firmware with its default pins, so nothing in the code has to change.

![Front](docs/board-top.png) ![Back](docs/board-bottom.png) ![Angle](docs/board-angle.png)

> **Not built yet.** All electrical and design rule checks pass, but no board has been made or measured. Print `docs/assembly-1to1.pdf` at 100 % and lay your own SuperMini, buttons and terminal block on it before you order.

## How it is wired

| Function | GPIO | Relay | Terminals |
|---|---|---|---|
| Up | 1 | K1 | 1, 2 |
| Stop | 10 | K2 | 3, 4 |
| Down | 4 | K3 | 5, 6 |
| Factory reset | 9 | the BOOT button on the SuperMini | |

- **Power:** a 5 V, 1 A charger on the SuperMini's USB-C socket. Don't feed the 5V pin from a second supply.
- **Buttons:** the three buttons switch the relay drivers directly, so they work without Wi-Fi, and even with no firmware loaded.
- **Interlock:** Up and Down are blocked in hardware as well as in the firmware. Each one's circuit passes through a normally closed contact of the other relay, so if both pull in, neither closes. Stop is never blocked.
- **Terminals:** isolated contacts, 30 V DC and 1 A at most. **Never connect mains.** Check your gate controller's button voltage first.
- **Settings:** leave "Active-low relay board" off, or all three relays stay on. Leave the output pins at their defaults.

## What was decided, and why

The firmware repo had no schematic or board, so there was nothing to move around: this is a first layout, drawn from the firmware and its README.

| Choice | Reason |
|---|---|
| SuperMini across the top, antenna over a notch on the left edge | Antenna and USB sit at opposite ends of the module. This puts both at a board edge |
| Relays and terminals on the right and bottom, everything 5 V on the left and top | Keeps the gate's wires at least 2.05 mm from the logic, with no ground copper under them |
| Signal relays (Omron G6K) instead of blue 10 A relays | Gold-plated contacts suit the tiny current of a button input, and they are a third of the height |
| 4.5 V coils | They still pull in at 3.6 V, which leaves room for the drop in a USB cable and the module's input diode |
| 1 uF on each driver input | Debounces the buttons and swallows glitches at power-up |
| 10 k pull-up on GPIO2 | Espressif recommends holding this boot pin high |
| Driver parts under the module | Saves about 8 mm of length. Solder them before the SuperMini |

**Assumptions to check:** USB-C as the only power source, a low-voltage gate controller, relays on the board rather than a separate relay module, and local Up / Stop / Down buttons. None of these is stated in the firmware repo.

## Files

| Path | What |
|---|---|
| `gate-remote.kicad_pro` | KiCad 10 project: schematic, board, rules |
| `docs/schematic.pdf` | Schematic |
| `docs/assembly.png` | Which part goes where. Fourteen reference names didn't fit on the board itself |
| `docs/gate-remote.step` | 3D model for the enclosure |
| `docs/erc.rpt`, `docs/drc.rpt` | Check results |
| `docs/design-checklist.md` | How the board meets the PCB design rules |
| `fab/gate-remote-v1.0-gerbers.zip` | Gerber and drill files, 2 layers, 1.6 mm, 1 oz |
| `fab/bom-jlcpcb.csv`, `fab/positions-jlcpcb.csv` | For machine assembly of the small parts. Check part rotation in the fab's preview |
| `fab/bom-hand-soldered.csv` | Buttons, terminal block and SuperMini |

## Building one

1. Solder the small parts, starting with the ones under the module.
2. Fit the relays with the bar on the body to the left, then the buttons and terminal block.
3. Check for shorts between 5V, 3V3 and G.
4. Fit the SuperMini last on its pin headers, antenna over the notch, USB to the right. Compare its pin names with the ones on the back of the board first.
5. Flash over USB, then press each button and check the terminals with a meter before you connect the gate.

Use a nylon screw or a plastic peg in the top left hole, because it is close to the antenna.
