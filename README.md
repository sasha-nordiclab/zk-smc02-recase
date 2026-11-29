# ZK-SMC02 recase with a silent TMC2209 driver

![Exploded view](render/zk-smc02_exploded.png)

A new 3D-printed housing for the ZK-SMC02 stepper motor controller, with a TMC2209 driver built in so that the
motor runs quietly.

[![Support me on Ko-fi](https://img.shields.io/badge/Ko--fi-support%20this%20project-ff5e5b?logo=ko-fi&logoColor=white)](https://ko-fi.com/nordiclab)

## Why

The ZK-SMC02 is a cheap, handy stepper controller. It has a display, a knob, CW / CCW / RUN-STOP buttons, speed
and direction settings and a menu. Its own output stage, though, makes the motor noisy and gives
no exact control of the phase current.

This project keeps everything that is good about the ZK-SMC02 and replaces only the part that is not:

- **Recase.** The stock housing and the stock driver board are removed. A printed housing of about the same size
  takes their place. It holds the controller board
  and the new driver board in one compact block that mounts in a panel cut-out.
- **TMC2209 integration.** The controller no longer drives the motor itself. It only sends STEP/DIR pulses to a
  BIGTREETECH TMC2209 module, which drives the motor in StealthChop mode: near-silent, smooth motion. The motor
  current is set exactly with the module's Vref trimmer.
- **Same controls.** Display, knob, buttons and menu work as before. Speed and direction are still set on the
  ZK-SMC02.

| Assembled | Rear: driver, heatsink, Vref trimmer |
| --- | --- |
| ![Assembled, front](render/zk-smc02_assembled_front.png) | ![Assembled, rear](render/zk-smc02_assembled_rear.png) |

Video, exploded turntable (9:16): [render/zk-smc02_exploded_reel.mp4](render/zk-smc02_exploded_reel.mp4)

**Status:** the electronics are built and the motor runs. The housing is modelled but **not printed yet**. Some
sizes come from photos and from the vendor model and still need measuring (see [Open points](#open-points)).

## How it works

```
ZK-SMC02 controller ──6-wire cable──> ElectroCookie board with TMC2209 ──> stepper motor
   display, knob, buttons               StealthChop, Vref current          (4-pin JST)
   STEP/DIR pulses + supply             24 V (2-pin JST)
```

The ZK-SMC02 has a header for an external driver: GND, EN, DIR, PUL, DC-, DC+. A 1:1 6-wire cable takes it to the
driver board:

| ZK-SMC02 | TMC2209 |
| --- | --- |
| PUL | STEP |
| DIR | DIR |
| DC+ | VS (motor supply, 24 V) |
| DC- | GND and EN (EN is active low, so the driver is always on) |

The driver is a BIGTREETECH TMC2209 V1.3 on an ElectroCookie 1/4-size protoboard (board model from our
[electrocookie-protoboard-cad](https://github.com/sasha-nordiclab/electrocookie-protoboard-cad) project). It has three JST XH connectors:
4-pin motor, 2-pin 24 V and 6-pin to the controller. All wires run on the solder side. The settings used: 24 V
supply, 1/8 microstep (MS1 and MS2 open), UART not used, and on the ZK-SMC02 menu F-09 = 160.

**Build guide:** [docs/driver-board.md](docs/driver-board.md) has the parts list, the hole-by-hole wiring with
the diagram and photos, the meter checks before power-on, the first power-on and the checks after the first run.

![Wiring diagram](docs/wiring-diagram.png)

Inside the housing the two boards face each other. The TMC2209 module faces the rear, so its Vref trimmer and a GND
point stay reachable through the open frame with a screwdriver and a probe. A 10 x 10 x 10 mm heatsink on the module
sticks out of the back.

## Setup

Sources: the ZK-SMC02 manual (menu on page 1, parameter table on page 2, buttons on page 4) and the BIGTREETECH
TMC2209 manual.

### Before the first power-on

- Only the ZK-SMC02 controller board (silkscreened ZK-SMC01-V3) is used. The stock driver board is removed,
  together with its motor output, current trimmer and S1 to S3 microstep switches.
- The TMC2209 microstepping is set by MS1 and MS2. Left open, they give 1/8 step: 200 x 8 = 1600 pulses per
  revolution. The SPREAD pin has an internal pull-down, so the driver starts in StealthChop.
- Never plug or unplug the motor while the supply is on.

### Motor current (Vref)

Set the current before you connect the motor. Turn the module's trimmer and measure Vref between the trimmer screw
and GND. The BIGTREETECH manual gives about 0.75 A per volt (factory setting 1.2 V = 0.9 A). Turning the trimmer
clockwise lowers the current. These figures are for V1.2; the V1.3 scaling has not been confirmed.

| Phase current, A | Vref, V |
| --- | --- |
| 0.65 | 0.87 |
| 0.70 | 0.93 |
| 0.80 | 1.07 |

Start low and raise the current only if the motor misses steps. 0.70 A was the starting point for a 1.0 A NEMA 17
(STEPPERONLINE 17HE08-1004S).

- Adjust with the motor unplugged, using a ceramic or plastic screwdriver.
- Keep the probe and the screwdriver away from the 24 V pins next to the trimmer. A slip onto VS once shorted the
  trimmer screw to 24 V.

### ZK-SMC02 menu

| Action | Effect |
| --- | --- |
| Hold the knob for more than 3 s | enter the parameter menu |
| Turn the knob | select a parameter, F-01 to F-13 (the selected one blinks) |
| Press the knob | open its value |
| Turn the knob | change the value |
| Press the knob again | step through the digits, then turn to set each one from 0 to 9 |
| Press RUN/STOP | back to the parameter list |
| Hold the knob for more than 3 s | save and leave; the values survive power-off |

### Parameters

F-09 must match the TMC2209 microstepping. It is pulses per revolution divided by 10, so 160 for 1/8 step. All
speeds and revolutions on the display are then correct.

Example program: two revolutions forward, two back, repeated (a rotating drum, for example).

| Parameter | Value | Meaning |
| --- | --- | --- |
| F-01 | P06 | forward F-02 pulses, pause F-07, reverse F-04 pulses, pause F-08, repeat F-06 times |
| F-09 | 160 | 1600 pulses per revolution (200 steps x 1/8) |
| F-02 | 3200 | forward pulses = 2 revolutions; entered as high part H000, low part 3200 (press the knob to switch) |
| F-04 | 3200 | reverse pulses = 2 revolutions |
| F-03 | 80.0 | forward speed, rpm |
| F-05 | 80.0 | reverse speed, rpm |
| F-07 | 0.4 | pause after forward, s |
| F-08 | 0.4 | pause after reverse, s |
| F-06 | cycles, or `----` | number of cycles, 0 to 9999, or endless |
| F-10 | 1 | second display line shows the cycle count (0 shows the delay) |
| F-11 | 0 | RUN/STOP slows down, then stops (1 stops at once) |
| F-12 | 010 | acceleration level, 001 slowest to 100 fastest; default 020 |
| F-13 | 001 | device address; leave as is |

### Running

1. Save and leave the menu.
2. Press CW. The cycle is two revolutions forward, a pause, two back, a pause, and so on.
3. RUN/STOP stops it. With F-11 = 0 the motor slows down first.
4. Turning the knob while the motor runs changes the speed, so leave it alone during a run.

At 80 rpm two revolutions take 1.5 s without acceleration. With 0.4 s pauses one cycle lasts at least 3.8 s. Time
a real cycle before you calculate F-06 for a given run time.

### If the motor clicks when it reverses

Try these in order:

1. Make the pauses F-07 and F-08 longer, 0.3 to 0.5 s. StealthChop reacts slowly to sudden changes of speed, and
   a load can turn the motor back during an instant reversal.
2. Lower the acceleration F-12 from 020 to about 005 to 010.
3. Run the motor without its load. If the click goes away, it comes from backlash in the drive; if it stays, it
   comes from the driver.

### Optional improvements

- VIO and finer microsteps. Leaving VIO open works in this build, but it is outside the TMC2209 datasheet. One
  wire from the +5V pin of the ZK board's UART header to VIO fixes that and lets you set 1/16 to 1/64 step: see
  [docs/driver-board.md](docs/driver-board.md#optional-vio-and-finer-microsteps).
- Bulk capacitor. The datasheet recommends about 100 uF on VS, close to the driver. The board has none yet.

## Printed parts

| Enclosure | Frame | Clamp strip |
| --- | --- | --- |
| ![Enclosure](render/parts/zk-smc02_Enclosure.png) | ![Frame](render/parts/zk-smc02_Frame.png) | ![Clamp strip](render/parts/zk-smc02_ClampStrip.png) |

| Part | File | Qty | Print orientation |
| --- | --- | --- | --- |
| Enclosure: front plate, flange and walls | `Enclosure` | 1 | front face on the bed |
| Frame: carries both boards | `Frame` | 1 | rear face on the bed |
| Clamp strip: holds the housing in a panel cut-out | `ClampStrip` | 2 | flat, wall face on the bed |

Reused from the stock ZK-SMC02, not printed: the knob, the three button caps and the front overlay plate with its
display window. The model contains them as fitted copies (`Knob`, `Button_CW` / `Button_CCW`, `Button_RunStop`,
`Overlay`, redrawn without lettering) to check the fit.

Files are in `export/`:

- `export/stl/`: one STL per part, already turned to its print orientation.
- `export/step/`: one STEP per part, in assembly coordinates.
- `export/step/zk-smc02_assembly.step`: the whole assembly, with the boards and the bought parts.

The parametric source is `zk-smc02_recase.FCStd` (FreeCAD 27.1, PartDesign). All sizes are in its `params`
spreadsheet.

Print settings:

- PETG, Bambu A1, 0.4 mm nozzle, 0.2 mm layers, 0.6 mm lines, 3 walls.
- No supports. The bed edges have a 0.4 mm chamfer.
- The ramps under the two board tabs overhang 45 deg; that prints fine in PETG.
- The frame counterbores open on the bed. A 0.2 mm sacrificial layer closes each 3.4 mm screw hole at the
  counterbore ceiling, so the ceiling prints as one plain bridge. Push the screw or a 3.4 mm drill through it.

The housing is 79 x 49 mm outside, with a 90 x 60 mm flange, for an 80 x 50 mm panel cut-out. It reaches
23.4 mm behind the panel front face, 33.6 mm with the heatsink.

To cut the panel by hand, print [docs/panel-cutout-template.pdf](docs/panel-cutout-template.pdf) at 100 % (actual
size) and follow the steps on the sheet: four 8 mm corner holes, then saw and file to the line. The SVG next to it
is the same sheet as a vector file.

## Hardware

| Item | Qty | Where |
| --- | --- | --- |
| ISO 4762 M3 x 16 socket head cap screw | 2 | from the frame rear, through the frame posts and the controller board, into the enclosure tabs (thread-forming in 2.5 mm pilots) |
| M2 x 5 pan head screw | 2 | ElectroCookie board to the frame bosses (1.7 mm pilots) |
| ISO 4762 M2 x 5 socket head cap screw | 2 | clamp strips to the side walls |
| ISO 4032 M2 hex nut | 2 | in the pockets inside the side walls |
| Aluminium heatsink 10 x 10 x 10 mm and a 2 mm thermal pad | 1 | on the TMC2209 cooling pad, next to the Vref trimmer |
| From the stock ZK-SMC02: knob, 3 button caps, overlay plate with window | 1 set | knob on the encoder shaft; caps and overlay behind the front plate |

## Assembly

1. Take the knob, the three button caps and the overlay plate from the stock housing. Push the caps through the
   overlay holes from behind; their flanges stay behind the plate.
2. Put the overlay plate, with the caps in it, in from inside.
   - Tilt it so that its edges pass the ramps under the two board tabs.
   - Lay it flat about 1.3 mm left of its place.
   - Slide it right against the stops along the top and right walls. The bottom-right tab then holds it from
     behind.
3. Put the controller board face down into the enclosure. Its two free holes sit on the tab pilots.
4. Screw the ElectroCookie board onto the frame bosses with two M2 screws, solder side towards the controller. The
   pins locate the other two corners.
5. Put the frame on the controller board. Its pins go into the board holes on the other diagonal. Fit the two
   M3 x 16 screws from the rear.
6. Put the nuts into their wall pockets. Push the housing into the panel cut-out from the front. Slide the clamp
   strips against the panel back and tighten the M2 screws.

The JST plugs leave through the open bottom wall.

## Open points

- Measure the overlay plate, the panel thickness (2 mm assumed) and the component heights.
- Stock knob, caps and overlay. Their copies in the model come from the stock 3D model, not from measurement:
  check the overlay thickness and that the caps sit freely in the front window.
- Print test coupons for the 1.7 mm and 2.5 mm pilots and the M2 nut pocket.
- Bottom-right board tab. It ends in a 1.3 mm ledge over the overlay slot, which is 0.61 mm high for a 0.56 mm
  plate. If the ledge droops in print, the overlay will not slide in: check it and file it flat.

## Third-party models

Besides the printed parts, the FreeCAD file contains these models as reference geometry, to check clearances:

| Model | Source | Licence |
| --- | --- | --- |
| Tactile switch 6 x 6 x 9.5 SMT | OLIMEX, `KiCAD_Footprints/OLIMEX_3Dmodels` | Apache-2.0 |
| JST XH S2B/S4B/S6B-XH-A horizontal (rear side walls cut off) | KiCad 3D library, `Connector_JST.3dshapes` | CC-BY-SA 4.0 with the KiCad library exception |

Everything else is our own work:

- The ElectroCookie Mini protoboard comes from our
  [electrocookie-protoboard-cad](https://github.com/sasha-nordiclab/electrocookie-protoboard-cad) project (STEP, STL and parametric FreeCAD source of five ElectroCookie boards,
  CC0).
- The controller board, encoder, LEDs, LCD and jumper wires are simple stand-ins.
- The knob, the button caps and the overlay (without its lettering) are copies of the reused stock parts, redrawn
  from their outer shape, for the fit check only.
- `TMC2209_Module` follows the layout of the BIGTREETECH TMC2209 V1.3: board, headers, chip, SMD parts and Vref
  trimmer. BIGTREETECH's own 3D model has no licence, so it is not included.

## Rendering

`tools/render_story.py` renders the pictures and the video from the open FreeCAD document over the freecad-mcp RPC.
It copies the visible parts into a temporary document, so the model is not changed.

- `python3 tools/render_story.py stills render`: assembly stills.
- `python3 tools/render_story.py parts render/parts`: one still per printed part.
- `python3 tools/render_story.py reel render/zk-smc02_exploded_reel.mp4`: the exploded turntable video.

## Support

If this project is useful to you, you can support my work on [Ko-fi](https://ko-fi.com/nordiclab).

<a href="https://ko-fi.com/C0C0JBOGL" target="_blank"><img height="36" style="border:0px;height:36px;" src="https://storage.ko-fi.com/cdn/kofi2.png?v=6" border="0" alt="Support me on Ko-fi" /></a>

Related project: [electrocookie-protoboard-cad](https://github.com/sasha-nordiclab/electrocookie-protoboard-cad), STEP,
STL and parametric FreeCAD models of ElectroCookie protoboards (CC0).

## Licence

[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). You may share and adapt the model, the
exports and the documentation for non-commercial use, with credit and under the same licence. The third-party part
models in `reference/parts/` keep their own licences, listed above. See [LICENSE](LICENSE) and `LICENSES/`.
