# Wi-Fi gate remote: hardware

A small board and a 3D printed case that add Wi-Fi to a gate opener. The board wires across the **Up / Stop / Down** button inputs of the gate controller and presses them from a web page, or from three buttons on the case. An ESP32-C3 SuperMini runs it, and it takes its power from the gate.

<p>
  <img src="pcb/docs/board-angle.png" alt="The board, 3D picture" width="48%">
  <img src="enclosure/images/assembled.png" alt="The closed case, 3D picture" width="48%">
</p>

> **Not built yet.** No board has been made and no case has been printed. These are computer pictures. The electrical and design rule checks pass, and the case was checked against the board in CAD only. Do the [paper check](#1-check-the-fit-on-paper) before you order.

This is the **optocoupler version**: it presses the inputs with three small optocouplers (transistor switches, about $0.08 each). The other option uses Songle SRD-05VDC-SL-C relays, on a longer board with its own case: [pull request 6](https://github.com/Zektopic/wifi-gate-remote-hardware/pull/6).

## At a glance

| | |
|---|---|
| Board | 48 x 82 mm, 2 layers, rounded corners |
| Case | 55.3 x 87.8 x 28.4 mm, plus 1.6 mm of button |
| Controller | ESP32-C3 SuperMini, plugged in as a module |
| Power | 12 V DC, 24 V DC or 24 V AC from the gate, through an LM2596 module. USB for the first flash |
| Outputs | Up, Stop and Down, each with its own button and light |
| Firmware | `wifi-gate-remote-esp-idf`, a separate repo that isn't public. It runs with its default pins |

- Up and Down can't be on together. The circuit blocks it even if the firmware crashes.
- The buttons work without Wi-Fi or firmware.
- A red light per output shows that it is really on. The board is silent.
- Hold-up through a supply dip is calculated at 27 ms on 12 V DC and 160 ms on 24 V, at average load.

## Does it suit your gate?

| Your gate controller | This version |
|---|---|
| DC button inputs, 3 to 30 V, up to about 2 mA | Works with the parts listed |
| AC inputs, or more than about 2 mA | Fit GAQY212GS solid-state relays in the same three places |
| Wants a **normally closed** Stop | Add one Omron G6K-2F-Y relay (K2) and set jumper JP2 |
| Very weak inputs | Fine. There are spots for extra resistors if long wires pick up noise |

The outputs have a **+ and a -**. Wired backwards on a 12 or 24 V input, the gate can see a button press by itself. How to measure your inputs first is in the [board guide](pcb/README.md#is-this-version-right-for-your-gate).

**Supply:** the parts to fit differ between DC and AC. On 24 V AC you need the **LM2596HV** module, a 63 V capacitor and all four diodes. The table is in the [board guide](pcb/README.md#what-to-fit-for-your-gates-supply) and printed on the board.

## What's in here

| Where | What |
|---|---|
| [`pcb/`](pcb/README.md) | Board guide, KiCad 10 project, [schematic](pcb/docs/schematic.pdf), [part placement](pcb/docs/assembly.png) |
| [`pcb/fab/`](pcb/fab) | Factory files: Gerbers, part lists, positions |
| [`pcb/docs/firmware-handover.md`](pcb/docs/firmware-handover.md) | Pins, tests and suggestions for the firmware |
| [`enclosure/`](enclosure/README.md) | Case guide, [STL](enclosure/stl) to print, [STEP](enclosure/step) to edit |

## Make one

### 1. Check the fit on paper

Print [`assembly-1to1.pdf`](pcb/docs/assembly-1to1.pdf) at 100 %. Lay your own SuperMini, LM2596 module, capacitor and terminals on it, because these differ between makers.

### 2. Order the board and parts

- Send [`gate-remote-v2.1-opto-gerbers.zip`](pcb/fab/gate-remote-v2.1-opto-gerbers.zip) to a board maker: 2 layers, 1.6 mm, 1 oz copper.
- Parts you solder by hand, with the choices for each supply: [`bom-hand-soldered.csv`](pcb/fab/bom-hand-soldered.csv).
- To have the small parts fitted for you, add [`bom-jlcpcb.csv`](pcb/fab/bom-jlcpcb.csv) and [`positions-jlcpcb.csv`](pcb/fab/positions-jlcpcb.csv), written for JLCPCB. Check the part rotation in the preview.

### 3. Print the case

<img src="enclosure/images/exploded.png" alt="The case taken apart: lid, three buttons, board, base" width="45%">

- Five parts, no supports: base, lid and three buttons from [`enclosure/stl/`](enclosure/stl).
- PETG or ASA, 0.2 mm layers. Not PLA, which softens near the warm LM2596.
- Print the base and one button first and try them. This is the same case as for board v2.0, so one printed for v2.0 fits too.

### 4. Put it together

1. Solder the small parts, the optocouplers, buttons and terminals, then the supply parts for your gate's voltage.
2. Fit the LM2596 module and set it to **5.1 V** before the SuperMini goes on. A new module can put out 20 V.
3. Fit the SuperMini and flash the firmware over USB, with the JP1 cap **off** and the gate's supply unplugged. Set your own passwords.
4. Unplug USB, then put the JP1 cap on. Press each button and check its terminals with a meter on diode test, red on + and black on -. Do this before you connect the gate.
5. Switch the gate's supply off, wire the terminals, then close the case with two M2 x 12 mm screws.

The full steps are in the [board guide](pcb/README.md#building-one) and the [case guide](enclosure/README.md#assembly).

## Safety

- **A gate can crush people.** Keep everyone clear while you wire and test. Keep the gate's own safety sensors connected, because this board doesn't replace them.
- **Never connect mains.** The outputs are for low-voltage button inputs only: 30 V DC and 2 mA with the optocouplers.
- **Take the JP1 cap off before you plug in USB.** Otherwise the gate's supply could reach your computer. On a 24 V AC supply, unplug the supply terminal too.
- **Don't run the DC parts on 24 V AC.** The capacitor and the module are under-rated for it.
- **The case isn't waterproof.** Keep it indoors or inside the gate controller's own dry box.
