# Printed case for the gate remote

Two shells and three push buttons, for the Songle relay version of board v2.1. Outside size 55.3 x 102.3 x 28.9 mm, plus 1.6 mm of button.

![Assembled case](images/assembled.png)
![Exploded view](images/exploded.png)
![Top view](images/top.png)

**Not test printed yet.** The fit was checked in CAD only, against the 3D model of the board. Print the base and one button first, and try them with your board, your ESP32-C3 SuperMini, your relays and your LM2596 module, since those differ between makers.

This case only fits the Songle version. The v2.0 board and the optocoupler version use a shorter one.

## Files

| Part | Print | Qty | Edit |
|---|---|---|---|
| Base | `stl/base.stl` | 1 | `step/base.step` |
| Lid | `stl/lid.stl` | 1 | `step/lid.step` |
| Up button | `stl/button_up.stl` | 1 | `step/button_up.step` |
| Stop button | `stl/button_stop.stl` | 1 | `step/button_stop.step` |
| Down button | `stl/button_down.stl` | 1 | `step/button_down.step` |

`step/case_assembled.step` holds all five parts in place. The source is `enclosure.py`, and every board number is in `board.json`.

## FreeCAD

[`freecad/gate-remote-case.FCStd`](freecad/gate-remote-case.FCStd) holds the five parts in place round board v2.1, Songle version. The case and the board are separate, coloured parts in it. They are plain solids without a history of steps, so you can measure, cut and add to them, but not change a number and rebuild. For that, use the script.

Checked in FreeCAD 1.1.3, apart from the script's own checks: every part is one closed solid, no part of the case touches the board, the screw holes line up, and the case goes together in the order below. FreeCAD and CadQuery use the same geometry engine, so this does not replace a test print. Nothing has been printed yet.

![The case in FreeCAD](images/freecad.png)

## Printing

- PETG or ASA. The LM2596 and the relay coils give off some heat and PLA softens in a hot spot, so don't use PLA.
- 0.2 mm layers, 0.4 mm nozzle, 3 walls, 20 % infill or more.
- No supports. The STL files already lie the right way up: base on its floor, lid on its top face, buttons on their flange.
- Use a light colour for the lid if you want to see the three status lights. A short tube leads each light up past the relays to a 0.4 mm skin just above its button.
- If a button feels tight, raise `BTN_FIT` in `enclosure.py` by 0.05 to 0.1 mm and export again.

## Assembly

You need two M2 x 12 mm pan head screws. They cut their own thread in the lid posts, so turn them gently.

1. Finish the board first, as `../pcb/README.md` says: set the LM2596 to 5.3 V, flash over USB, then fit the JP1 cap. None of these can be reached with the case shut.
2. Wire both terminal blocks. Their screws are also only reachable with the case open.
3. Lay the lid face down and drop the three buttons in, arrows facing out.
4. Lower the board onto the lid posts, parts facing down, with the switches over the buttons and the cables in the end slot.
5. Put the base on top. Its two printed pegs go through the holes at the SuperMini end, and that end clicks shut.
6. Drive the two screws in from the base side, at the terminal end.

To open it, switch off the gate's supply, undo the two screws and pull the SuperMini end apart.

## How it works

- **USB is closed on purpose.** The JP1 cap has to come off before USB goes in, and it sits inside the case. So the wall by the USB port is a 0.8 mm cover, and opening the case gives you both. After the first flash, update over Wi-Fi.
- **Running from USB instead of the gate?** Leave the JP1 cap off and cut the cover out with a knife, along the recess you can see from inside. The port sits 28 mm behind the wall, and the hole takes a plug body up to 12.5 x 7 mm. To print it open, remove `"closed": true` from `board.json` and export again.
- **Cooling:** slots above and beside the LM2596. Keep them clear.
- **Buttons:** each cap rests on the board's own switch, which springs it back. A flange inside the lid stops it falling out, and the oblong shape stops it turning. The caps are 12.8 mm long, because the relays stand 6 mm taller than the switches, and they sit 1.75 mm left of the switch centres to clear the relays.
- **Antenna:** the hole nearest the antenna gets a printed peg instead of a screw, so no metal sits beside it. Print the case in plain plastic, not a carbon or metal filled one.
- **Factory reset:** open the case to reach the BOOT button. Its place differs between SuperMini makers. Once you've measured yours, you can add a hole through `pinholes` in `board.json`, for example `{"x": 8, "y": 6, "d": 2}`.
- **Weather:** this case is not sealed, and rain can get in at the slots and the cables. Keep it indoors or inside the gate controller's own dry box.

## Rebuilding

```
pip install -r requirements.txt
python enclosure.py     # writes stl/ and step/
python check.py         # fit against the board model, closed meshes, STEP against STL
python render.py        # pictures, needs a display or xvfb-run
```

`check.py` and `render.py` read the board model from `../pcb/docs/gate-remote.step`.

![Cut through the buttons](images/section_buttons.png)
