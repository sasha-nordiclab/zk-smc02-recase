# ZK-SMC02 recase with a silent TMC2209 driver

![Exploded view](render/zk-smc02_exploded.png)

A new 3D-printed housing for the ZK-SMC02 stepper motor controller, with a TMC2209 driver built in so that the
motor runs quietly.

## Why

The ZK-SMC02 is a cheap, handy stepper controller. It has a display, a knob, CW / CCW / RUN-STOP buttons, speed
and direction settings and a menu. Its own output stage, though, makes the motor noisy and gives
no exact control of the phase current.

This project keeps everything that is good about the ZK-SMC02 and replaces only the part that is not:

- **Recase.** The stock housing is replaced by a printed one of about the same size. It holds the controller board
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

The driver is a BIGTREETECH TMC2209 V1.3 on an ElectroCookie 1/4-size protoboard. It has three JST XH connectors:
4-pin motor, 2-pin 24 V and 6-pin to the controller. All wires run on the solder side. The settings used: 24 V
supply, 1/8 microstep (MS1 and MS2 open), UART not used, and on the ZK-SMC02 menu F-09 = 160.

Inside the housing the two boards face each other. The TMC2209 module faces the rear, so its Vref trimmer and a GND
point stay reachable through the open frame with a screwdriver and a probe. A 10 x 10 x 10 mm heatsink on the module
sticks out of the back.

## Printed parts

![Enclosure](render/parts/zk-smc02_Enclosure.png)

| | | | |
| --- | --- | --- | --- |
| ![Frame](render/parts/zk-smc02_Frame.png) | ![Clamp strip](render/parts/zk-smc02_ClampStrip.png) | ![Knob](render/parts/zk-smc02_Knob.png) | ![Overlay](render/parts/zk-smc02_Overlay.png) |
| ![Button CW / CCW](render/parts/zk-smc02_Button_CW.png) | ![Button RUN-STOP](render/parts/zk-smc02_Button_RunStop.png) | | |

| Part | File | Qty | Print orientation |
| --- | --- | --- | --- |
| Enclosure: front plate, flange and walls | `Enclosure` | 1 | front face on the bed |
| Frame: carries both boards | `Frame` | 1 | rear face on the bed |
| Clamp strip: holds the housing in a panel cut-out | `ClampStrip` | 2 | flat, wall face on the bed |
| Knob for the EC11 encoder (D shaft 6 mm, flat 4.5) | `Knob` | 1 | bottom face on the bed |
| Button cap CW / CCW (domed) | `Button_CW` | 2 | flange on the bed |
| Button cap RUN-STOP (flatter dome) | `Button_RunStop` | 1 | flange on the bed |
| Overlay plate, if the stock one is missing (0.56 mm sheet) | `Overlay` | 1 | flat |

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

The housing is 75.0 x 42.4 mm outside, with an 83.0 x 50.4 mm flange. It goes 15.86 mm deep behind the panel,
plus the heatsink.

## Hardware

| Item | Qty | Where |
| --- | --- | --- |
| ISO 4762 M3 x 16 socket head cap screw | 2 | from the frame rear, through the frame posts and the controller board, into the enclosure tabs (thread-forming in 2.5 mm pilots) |
| M2 x 5 pan head screw | 2 | ElectroCookie board to the frame bosses (1.7 mm pilots) |
| ISO 4762 M2 x 5 socket head cap screw | 2 | clamp strips to the side walls |
| ISO 4032 M2 hex nut | 2 | in the pockets inside the side walls |
| Aluminium heatsink 10 x 10 x 10 mm and a 2 mm thermal pad | 1 | on the TMC2209 cooling pad, next to the Vref trimmer |
| Overlay plate: the stock one, or the printed `Overlay` | 1 | behind the front plate |

## Assembly

1. Push the three button caps through the overlay holes from behind. Their flanges stay behind the plate.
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
- Tactile switch height. The button caps assume 9.5 mm tall switches. Each cap rests on the plunger, with its
  flange behind the overlay, and stands 1.2 mm proud of the front. For other switches, change `tact_h`.
- Encoder shaft. The knob assumes an EC11 encoder with a 20 mm D shaft (6 mm, flat 4.5 mm over 7 mm). For a
  knurled shaft, change `enc_flat`, `enc_flat_l` or the bore.
- Print test coupons for the 1.7 mm and 2.5 mm pilots and the M2 nut pocket.
- Bottom-right board tab. It ends in a 1.3 mm ledge over the overlay slot, which is 0.61 mm high for a 0.56 mm
  plate. If the ledge droops in print, the overlay will not slide in: check it and file it flat.

## Third-party models

Besides the printed parts, the FreeCAD file contains these models as reference geometry, to check clearances:

| Model | Source | Licence |
| --- | --- | --- |
| Tactile switch 6 x 6 x 9.5 SMT | OLIMEX, `KiCAD_Footprints/OLIMEX_3Dmodels` | Apache-2.0 |
| JST XH S2B/S4B/S6B-XH-A horizontal (rear side walls cut off) | KiCad 3D library, `Connector_JST.3dshapes` | CC-BY-SA 4.0 with the KiCad library exception |
| ElectroCookie Mini protoboard | `electrocookie-protoboard-cad` | CC0 1.0 |

Everything else is drawn for this project:

- The controller board, encoder, LEDs, LCD and jumper wires are simple stand-ins.
- The knob, the button caps and the overlay (without its lettering) are redrawn from the outer shape of the stock
  parts.
- `TMC2209_Module` follows the layout of the BIGTREETECH TMC2209 V1.3: board, headers, chip, SMD parts and Vref
  trimmer. BIGTREETECH's own 3D model has no licence, so it is not included.

## Rendering

`tools/render_story.py` renders the pictures and the video from the open FreeCAD document over the freecad-mcp RPC.
It copies the visible parts into a temporary document, so the model is not changed.

- `python3 tools/render_story.py stills render`: assembly stills.
- `python3 tools/render_story.py parts render/parts`: one still per printed part.
- `python3 tools/render_story.py reel render/zk-smc02_exploded_reel.mp4`: the exploded turntable video.

## Licence

[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). You may share and adapt the model, the
exports and the documentation for non-commercial use, with credit and under the same licence. The third-party part
models in `reference/parts/` keep their own licences, listed above. See [LICENSE](LICENSE) and `LICENSES/`.
