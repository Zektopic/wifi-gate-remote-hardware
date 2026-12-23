# Printed case for the gate remote

Two shells and three push buttons, sized around board v1.0. Outside size 31.3 x 80.8 x 23.2 mm, plus 1.6 mm of button.

![Assembled case](images/assembled.png)
![Exploded view](images/exploded.png)

**Not test printed yet.** The fit was checked in CAD only, against the 3D model of the board. Print the base and one button first, and try them with your board and your ESP32-C3 SuperMini, since those modules differ between makers.

## Files

| Part | Print | Qty | Edit |
|---|---|---|---|
| Base | `stl/base.stl` | 1 | `step/base.step` |
| Lid | `stl/lid.stl` | 1 | `step/lid.step` |
| Up button | `stl/button_up.stl` | 1 | `step/button_up.step` |
| Stop button | `stl/button_stop.stl` | 1 | `step/button_stop.step` |
| Down button | `stl/button_down.stl` | 1 | `step/button_down.step` |

`step/case_assembled.step` holds all five parts in place. The source is `enclosure.py`, and every board number is in `board.json`.

## Printing

- PETG or ASA. PLA softens in a hot spot, so avoid it near a gate motor or in the sun.
- 0.2 mm layers, 0.4 mm nozzle, 3 walls, 20 % infill or more.
- No supports. The STL files already lie the right way up: base on its floor, lid on its top face, buttons on their flange.
- Use a light colour for the lid if you want to see the three status lights. They shine through a 0.4 mm skin just above each button.
- If a button feels tight, raise `BTN_FIT` in `enclosure.py` by 0.05 to 0.1 mm and export again.

## Assembly

You need three M2 x 12 mm pan head screws. They cut their own thread in the lid posts, so turn them gently.

1. Wire the terminal block first. Its screws are only reachable with the case open.
2. Lay the lid face down and drop the three buttons in, arrows facing out.
3. Lower the board onto the lid posts, parts facing down, with the switches over the buttons and the cables in the end slot.
4. Put the base on top. The printed peg goes through the hole next to the antenna, and the end by the module clicks shut.
5. Drive the three screws in from the base side.

Undo the three screws and pull the module end apart to open it.

## How it works

- **Buttons:** each cap rests on the board's own switch, which springs it back. A flange inside the lid stops it falling out, and the oblong shape stops it turning.
- **Antenna:** the hole nearest the antenna gets a printed peg instead of a screw, so no metal sits beside it. Print the case in plain plastic, not a carbon or metal filled one.
- **USB-C:** the opening takes a plug body up to about 12.5 x 7 mm. It is placed for a SuperMini soldered on 2.5 mm pin headers. In taller sockets the port sits 6 mm higher, so change `usb` in `board.json` and export again.
- **Factory reset:** there is no hole for the BOOT button, because its place differs between SuperMini makers. Open the case to reach it, or measure yours and add it to `pinholes` in `board.json`, for example `{"x": 8, "y": 6, "d": 2}`.
- **Weather:** this case is not sealed. It is meant for indoors or inside the gate controller's own dry box. Rain can get in at the cable slot, the USB opening and around the buttons.

## Rebuilding

```
pip install -r requirements.txt
python enclosure.py     # writes stl/ and step/
python check.py         # fit against the board model, closed meshes, STEP against STL
python render.py        # pictures, needs a display or xvfb-run
```

`check.py` and `render.py` read the board model from `../pcb/docs/gate-remote.step`.

![Cut through the buttons](images/section_buttons.png)
