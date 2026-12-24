# Firmware handover: gate remote board v2.1, optocoupler version

For whoever works on `wifi-gate-remote-esp-idf`. Checked against commit `5530220` (main).

**Nothing has to change for this board.** It behaves like v2.0 to the firmware. The current firmware runs on it with its default settings. The changes below are improvements, in order of value.

## Pin map

| GPIO | On the board | Firmware setting |
|---|---|---|
| 1 | Up optocoupler, active high | `GATE_PIN_UP`, default 1 |
| 4 | Down optocoupler, active high | `GATE_PIN_DOWN`, default 4 |
| 10 | Stop optocoupler (and relay K2 if fitted), active high | `GATE_PIN_STOP`, default 10 |
| 9 | BOOT button on the SuperMini, factory reset | `GATE_RESET_BUTTON_GPIO`, default 9 |
| 2 | 10 k pull-up to 3.3 V, boot pin | don't use |
| 8 | The SuperMini's own light, boot pin | don't use |
| 0, 3, 5, 6, 7, 20, 21 | not connected | free |

`GATE_ACTIVE_LOW` must stay `n`. With it on, Stop stays on when idle, and Up and Down stay blocked by the interlock.

## What can stay as it is

| Point | Why nothing changes |
|---|---|
| Power from the gate (LM2596) | The firmware sees the same 5V pin |
| Active-low and active-high gate inputs | The outputs are isolated from the board. Polarity is set by where the wires go |
| Weak gate pull-ups | Handled by the output and the optional R41 to R43. Do **not** switch on internal pull-ups for this: the GPIOs never touch the gate |
| Normally closed Stop | Needs relay K2 fitted and jumper JP2 on NC. The Stop output still pulses high. The contact opens instead of closing |
| Interlock | `gate_trigger()` releases the others first, and the driver circuit blocks Up against Down as well |
| Output pins at start | `setup_pin()` sets the level before it enables the driver, so there is no glitch |

## Start, reset and power dips

| State | GPIO1, 4, 10 | Outputs |
|---|---|---|
| Unpowered | none | all off. An NC Stop through K2 is closed, so the gate still works |
| Reset and boot loader | floating, held low by 100 k on the driver | off |
| `gate_init()` onwards | driven low | off |
| Pulse | high for the pulse time | on roughly 4 ms later, off roughly 10 ms after the pulse ends (calculated) |
| Power dip during a pulse | back to floating | off. The pulse is **not** resumed after restart, and should not be |

- C4 carries the board through about 8 ms (12 V DC) to 50 ms (24 V) with no supply at the worst load. Longer dips restart it. The status page already reports "brownout (power dip)" from `esp_reset_reason()`.
- The 1 uF on each driver delays switching as shown above. The 200 ms minimum pulse leaves plenty of room.

## Suggested changes

1. **Block GPIO2 and GPIO8 as outputs.** The README says boot pins can't be selected, but `gate_pin_valid()` returns `pin <= 8 || pin == 10` on the C3, so 2 and 8 pass. Nothing on this board is wired to them, so the output would silently do nothing, and on a loose relay board GPIO2 or GPIO8 can click a relay or stop the chip from starting. Suggested: `return (pin <= 7 && pin != 2) || pin == 10;`. A stored bad pin already falls back to the defaults.
2. **Shorter default pulse.** `GATE_PULSE_MS` is 3000. Gate inputs are made for a push button, and 500 to 1000 ms is a normal press. A controller may read a long press differently, so check its manual. It is adjustable in Settings, so this is only a better starting point. Existing devices keep their stored value.
3. **Don't update while the gate moves.** Refuse an update while `gate_remaining_ms()` is above 0 for any output, and tell the user to let the gate stop first. Motor dips are the likeliest cause of a failed write. Rollback is already on, so a bad image recovers.
4. **Count brownouts.** Keep a small counter in NVS, raised once at start when the reason is `ESP_RST_BROWNOUT`, and show it on the status page. It tells you whether C4 is big enough at a real gate.
5. **Lower transmit power after a brownout.** Offer it as a hint on the status page. Sending is the largest load. Medium (15 dBm) is often enough.

No new settings are needed for the board. Item 4 adds one stored number.

## Things to know

- **The three buttons bypass the firmware.** They work the drivers directly and no GPIO reads them, so the web page can't show a local press. If someone presses Down while the web page holds Up, the interlock keeps both off until one lets go.
- **There is no click.** An optocoupler is silent. The red light is the only sign that an output is on, so the status page matters more.
- **USB:** pull the JP1 cap before plugging in. On a 24 V AC gate supply, unplug the supply terminal too. The reasons are in `pcb/README.md`.
- **Don't store passwords or network names in the repo** for tests. Use the settings page or a local `sdkconfig`.

## Tests

Run 1 to 6 on the bench with USB power and the JP1 cap off, nothing on J1 but a meter. Run 7 to 12 with the real supply.

| # | Do this | Expect |
|---|---|---|
| 1 | Power on, watch the three lights for 10 s | None lights, not even briefly |
| 2 | Hold reset, release it, repeat five times | None lights |
| 3 | Trigger Up from the web page. Meter on diode test, red on UP+, black on UP- | Up light on and about 0.1 to 0.7 V for the pulse time, then open |
| 4 | Same for Stop (ST+, ST-) and Down (DN+, DN-) | Same. With K2 fitted and JP2 on NC, the Stop pair is closed at rest and open during the pulse |
| 5 | Trigger Up, then Down within the pulse | Up goes out before Down comes on. Never both |
| 6 | Trigger Up from the web page and hold the Down button on the board | Both lights go out, neither pair conducts |
| 7 | JP1 cap on, USB unplugged, gate supply on | 4.6 to 4.9 V at the 5V pin. Web page loads |
| 8 | Load the web page repeatedly while an output is on | No restart. Reset reason stays "power on" |
| 9 | Connect the real gate inputs, + to the higher voltage. Measure each pair with nothing pressed, then pressed | Unpressed: the same voltage as before you connected the board. Pressed: under 1 V |
| 10 | Run the gate motor through start, stop and reverse, five times | No restart, and no output comes on by itself |
| 11 | Cut the gate supply in the middle of an Up pulse, then restore it | The output goes off at once and does not come on again after restart |
| 12 | Update over Wi-Fi with the gate standing still | New version runs, settings kept |

None of these has been run. No board has been built yet.
