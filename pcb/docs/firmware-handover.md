# Firmware handover: gate remote board v2.1, Songle relay version

For whoever works on `wifi-gate-remote-esp-idf`. Checked against commit `5530220` (main).

**Nothing has to change for this board.** It behaves like v2.0 to the firmware. The current firmware runs on it with its default settings. The changes below are improvements, in order of value.

## Pin map

| GPIO | On the board | Firmware setting |
|---|---|---|
| 1 | Up relay, active high | `GATE_PIN_UP`, default 1 |
| 4 | Down relay, active high | `GATE_PIN_DOWN`, default 4 |
| 10 | Stop relay, active high | `GATE_PIN_STOP`, default 10 |
| 9 | BOOT button on the SuperMini, factory reset | `GATE_RESET_BUTTON_GPIO`, default 9 |
| 2 | 10 k pull-up to 3.3 V, boot pin | don't use |
| 8 | The SuperMini's own light, boot pin | don't use |
| 0, 3, 5, 6, 7, 20, 21 | not connected | free |

`GATE_ACTIVE_LOW` must stay `n`. With it on, Stop stays on when idle, and Up and Down stay blocked by the interlock.

## What can stay as it is

| Point | Why nothing changes |
|---|---|
| Power from the gate (LM2596) | The firmware sees the same 5V pin |
| Active-low and active-high gate inputs | The relays are isolated contacts. Polarity is set by where the wires go |
| Weak gate pull-ups | Handled by the contact and the optional R41 to R43. Do **not** switch on internal pull-ups for this: the GPIOs never touch the gate |
| Normally closed Stop | Solder jumper JP2. The Stop output still pulses high. The contact opens instead of closing |
| Interlock | `gate_trigger()` releases the others first, and Q4 and Q5 block Up against Down in the drivers as well |
| Output pins at start | `setup_pin()` sets the level before it enables the driver, so there is no glitch |

## Start, reset and power dips

| State | GPIO1, 4, 10 | Relays |
|---|---|---|
| Unpowered | none | all released. An NC Stop is closed, so the gate still works |
| Reset and boot loader | floating, held low by 100 k on the driver | released |
| `gate_init()` onwards | driven low | released |
| Pulse | high for the pulse time | the driver switches 2 to 7 ms later and lets go 7 to 15 ms after the pulse ends (calculated). The relay adds up to 10 ms each way (datasheet) |
| Power dip during a pulse | back to floating | released. The pulse is **not** resumed after restart, and should not be |

- C4 carries the board through about 7 ms (12 V DC) to 41 ms (24 V) with no supply at the worst load. Longer dips restart it. The status page already reports "brownout (power dip)" from `esp_reset_reason()`.
- The 1 uF on each driver delays switching as shown above. The 200 ms minimum pulse leaves plenty of room.
- Each relay coil takes 71 mA, three times as much as in v2.0. Worst case, with Wi-Fi sending and Stop plus one direction on, the 5 V rail carries about 0.5 A (calculated).

## Suggested changes

1. **Block GPIO2 and GPIO8 as outputs.** The README says boot pins can't be selected, but `gate_pin_valid()` returns `pin <= 8 || pin == 10` on the C3, so 2 and 8 pass. Nothing on this board is wired to them, so the output would silently do nothing, and on a loose relay board GPIO2 or GPIO8 can click a relay or stop the chip from starting. Suggested: `return (pin <= 7 && pin != 2) || pin == 10;`. A stored bad pin already falls back to the defaults.
2. **Shorter default pulse.** `GATE_PULSE_MS` is 3000. Gate inputs are made for a push button, and 500 to 1000 ms is a normal press. A controller may read a long press differently, so check its manual. It is adjustable in Settings, so this is only a better starting point. Existing devices keep their stored value.
3. **Don't update while the gate moves.** Refuse an update while `gate_remaining_ms()` is above 0 for any output, and tell the user to let the gate stop first. Motor dips are the likeliest cause of a failed write. Rollback is already on, so a bad image recovers.
4. **Count brownouts.** Keep a small counter in NVS, raised once at start when the reason is `ESP_RST_BROWNOUT`, and show it on the status page. It tells you whether C4 is big enough at a real gate.
5. **Lower transmit power after a brownout.** Offer it as a hint on the status page. Sending is the largest load. Medium (15 dBm) is often enough.

No new settings are needed for the board. Item 4 adds one stored number.
6. **Leave a gap when the direction changes.** Wait at least 50 ms between releasing Up and starting Down, and the other way round. These relays are slower to let go than the ones in v2.0, and here the interlock is in the drivers, not in the contacts. The hardware should already separate them, but only by a few milliseconds.

## Things to know

- **The three buttons bypass the firmware.** They drive the relays directly and no GPIO reads them, so the web page can't show a local press. If someone presses Down while the web page holds Up, the interlock lets both relays go until one request ends.
- **A worn contact looks like a missed press.** The firmware can't see whether the gate got the press. If Up sometimes does nothing on a weak input, suspect the relay contact before the code.
- **USB:** pull the JP1 cap before plugging in. On a 24 V AC gate supply, unplug the supply terminal too. The reasons are in `pcb/README.md`.
- **Don't store passwords or network names in the repo** for tests. Use the settings page or a local `sdkconfig`.

## Tests

Run 1 to 6 on the bench with USB power and the JP1 cap off, nothing on J1 but a meter. Run 7 to 11 with the real supply.

| # | Do this | Expect |
|---|---|---|
| 1 | Power on, watch all three relays for 10 s | No click, no status light |
| 2 | Hold reset, release it, repeat five times | No click |
| 3 | Trigger Up from the web page | Up light on, terminals 1 and 2 closed for the pulse time, then open. Under 1 ohm while closed |
| 4 | Same for Stop (3, 4) and Down (5, 6) | Same. With JP2 on NC, 3 and 4 are closed at rest and open during the pulse |
| 5 | Trigger Up, then Down within the pulse | Up opens before Down closes. Never both closed |
| 6 | Trigger Up from the web page and hold the Down button on the board | Both lights go out, neither pair closed |
| 7 | JP1 cap on, USB unplugged, gate supply on | 4.8 to 5.1 V at the 5V pin. Web page loads |
| 8 | Load the web page repeatedly while Stop and Up are both on | No restart. Reset reason stays "power on" |
| 9 | Run the gate motor through start, stop and reverse, five times | No restart. If there is one, the reason reads brownout |
| 10 | Cut the gate supply in the middle of an Up pulse, then restore it | Relay releases at once. It does not pull in again after restart |
| 11 | Update over Wi-Fi with the gate standing still | New version runs, settings kept |

None of these has been run. No board has been built yet.
