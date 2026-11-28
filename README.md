# ZK-SMC02 recase for an external TMC2209

A 3D-printed housing for the ZK-SMC02 stepper motor controller (controller board silkscreened ZK-SMC01-V3). In
this build the controller drives an external TMC2209 STEP/DIR driver instead of its own output stage. The front
panel stays as it is: display, encoder, CW / CCW / RUN-STOP buttons and the two LEDs. The driver sits on an
ElectroCookie 1/4-size protoboard behind the controller.

Modelled in FreeCAD 27.1 (PartDesign). All sizes are in the `params` spreadsheet.

| Assembled | Exploded | Rear |
| --- | --- | --- |
| ![Assembled, front](render/zk-smc02_assembled_front.png) | ![Exploded view](render/zk-smc02_exploded.png) | ![Assembled, rear](render/zk-smc02_assembled_rear.png) |

Exploded turntable video: [render/zk-smc02_exploded_reel.mp4](render/zk-smc02_exploded_reel.mp4). One still per printed
part is in `render/parts/`.

**Status: not printed yet.** Several sizes come from photos and from the vendor STEP and have not been measured.
See [Open points](#open-points).

## Printed parts

| Part | Body | Qty | Print orientation |
| --- | --- | --- | --- |
| Enclosure: front plate, flange and walls | `Enclosure` | 1 | front face on the bed |
| Frame: carries both boards | `Frame` | 1 | rear face on the bed |
| Clamp strip: holds the housing in a panel cut-out | `ClampStrip` | 2 | flat, wall face on the bed |
| Overlay plate, if the stock one is missing (0.56 mm sheet) | `Overlay` | 1 | flat |
| Knob for the EC11 encoder (D shaft 6 mm, flat 4.5) | `Knob` | 1 | bottom face on the bed |
| Button cap CW / CCW (domed) | `Button_CW` | 2 | flange on the bed |
| Button cap RUN-STOP (flatter dome) | `Button_RunStop` | 1 | flange on the bed |

Ready-made files are in `export/`. `export/step/` holds one STEP per part, in model coordinates, so the parts fit
together as assembled. `export/stl/` holds one STL per part, already turned to its print orientation and standing
on Z 0. `export/step/zk-smc02_assembly.step` is the whole assembly, with the boards and the bought parts.

- Material: PETG. Bambu A1, 0.4 mm nozzle, 0.2 mm layers, 0.6 mm lines, 3 walls.
- No supports. The bed edges have a 0.4 mm chamfer.
- The ramps under the two board tabs overhang 45 deg; that prints fine in PETG.
- The frame counterbores open on the bed. A 0.2 mm sacrificial layer closes each 3.4 mm screw hole at the
  counterbore ceiling, so the ceiling prints as one plain bridge. Push the screw or a 3.4 mm drill through it.
- The enclosure outside is 75.0 x 42.4 mm, with an 83.0 x 50.4 mm flange. Depth behind the panel is 15.86 mm plus
  the flange.

## Hardware

| Item | Qty | Where |
| --- | --- | --- |
| ISO 4762 M3 x 16 socket head cap screw | 2 | From the frame rear, through the frame posts and the controller board, into the enclosure tabs (thread-forming in 2.5 mm pilots) |
| M2 x 5 pan head screw | 2 | ElectroCookie board to the frame bosses (1.7 mm pilots) |
| ISO 4762 M2 x 5 socket head cap screw | 2 | Clamp strips to the side walls |
| ISO 4032 M2 hex nut | 2 | In the pockets inside the side walls |
| Aluminium heatsink 10 x 10 x 10 mm and a 2 mm thermal pad | 1 | On the rear face of the TMC2209 module, on its cooling pad (8.81 x 10.19 mm, next to the Vref trimmer); it stands about 10 mm out of the frame rear |
| Overlay plate: the stock one, or Body `Overlay` (0.56 mm sheet) | 1 | Slides in from inside, behind the front plate |

## Assembly

1. Push the three button caps through the overlay holes from behind; their flanges stay behind the plate. Then
   put the overlay plate, with the caps in it, in from inside, tilted, with its edges past the ramps under the two board tabs. Lay it
   flat about 1.3 mm left of its place, then slide it right against the stops along the top and right walls. The
   bottom-right tab then holds it from behind.
2. Put the controller board face down into the enclosure. Its two free holes sit on the tab pilots.
3. Screw the ElectroCookie board, solder side towards the controller, onto the frame bosses. Use two M2 screws.
   The pins locate the other two corners.
4. Put the frame on the controller board. Its pins go into the board holes at the other diagonal. Then fit the
   two M3 x 16 screws from the rear.
5. Push the housing into the panel cut-out from the front, with the nuts already in their wall pockets. Slide the
   clamp strips against the panel back and tighten the M2 screws.

The open frame centre leaves the TMC2209 Vref trimmer and a GND point reachable from the rear. The JST plugs
leave through the open bottom wall.

## Open points

- Measure the overlay plate, the panel thickness (2 mm assumed) and the component heights.
- The button caps assume 9.5 mm tall tactile switches: each cap rests on the plunger, with its flange behind the
  overlay, and stands 1.2 mm proud of the front. Change `tact_h` for other switches.
- The knob assumes an EC11 encoder with a 20 mm D shaft (6 mm, flat 4.5 mm over 7 mm). Change `enc_flat`,
  `enc_flat_l` or the bore for a knurled shaft.
- Print test coupons for the 1.7 mm and 2.5 mm pilots and the M2 nut pocket.
- The bottom-right board tab ends in a 1.3 mm ledge over the overlay slot (0.61 mm high for a 0.56 mm plate). If
  it droops in print, the overlay will not slide in: check it and file it flat.

## Third-party models

Besides the printed parts, the FreeCAD file contains these models as reference geometry, to check clearances:

| Model | Source | Licence |
| --- | --- | --- |
| Tactile switch 6 x 6 x 9.5 SMT | OLIMEX, `KiCAD_Footprints/OLIMEX_3Dmodels` | Apache-2.0 |
| JST XH S2B/S4B/S6B-XH-A horizontal (rear side walls cut off) | KiCad 3D library, `Connector_JST.3dshapes` | CC-BY-SA 4.0 with the KiCad library exception |
| ElectroCookie Mini protoboard | `electrocookie-protoboard-cad` | see that project |

The controller board, encoder, LEDs, LCD and jumper wires are simple stand-ins drawn for this project. The knob
and the button caps are redrawn from the outer shape of the stock parts. `TMC2209_Module` is a simple stand-in drawn for this project (StepStick board, headers, pins, chip, trimmer)
for the BIGTREETECH TMC2209 module, whose source model cannot be redistributed. The Body `Overlay` is the stock ZK-SMC02 overlay plate, redrawn without
its lettering: it has the window, button, encoder and LED openings.

## Rendering

`tools/render_story.py` renders the stills and the exploded reel from the open FreeCAD document over the
freecad-mcp RPC (`python3 tools/render_story.py stills render`, `parts render/parts`, `reel render/zk-smc02_exploded_reel.mp4`). It copies
the visible parts into a temporary document, so the model is not changed.

## Licence

The model, the exports and the documentation are licensed under
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). You may share and adapt them for
non-commercial use, with credit and under the same licence. The third-party part models in `reference/parts/` keep
their own licences, listed above. See [LICENSE](LICENSE) and `LICENSES/`.
