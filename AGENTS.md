# ZK-SMC02 recase for an external TMC2209

Printed enclosure for the ZK-SMC02 stepper controller driving the Panterla drum motor through an external TMC2209
STEP/DIR board instead of its own output stage. The ZK keeps its display, knob, buttons and menu.

## Environment

- FreeCAD 27.1, modelling only through the fdmkit MCP tool `run(expr)` and the fdmkit skill
  (`../fdmkit/skill/rules.md`, `../fdmkit/KNOWN_ISSUES.md`). General rules: `../AGENTS.md`.
- Printer: Bambu A1, 0.4 nozzle, PETG. Git: branch `main`, `origin` = github.com/sasha-nordiclab/zk-smc02-recase (public, since 2026-11-28); push after each commit.
  Committed text is English only. One working FCStd, edited in place; history in Git. `*.FCBak`, `lancedb/` ignored.
- This is the publishable project (since 2026-11-28): commit nothing without a redistribution licence, no personal
  paths, names or photo metadata (strip EXIF). The earlier private project with the stock STEP and its history is
  archived in `../_archive/zk-smc02_recase-private-2026-11-28.zip`: read-only, never restore its files here.

## Files

| File | Holds |
| --- | --- |
| `zk-smc02_recase.FCStd` | the one model: board stand-ins, Bodies `Frame`, `Enclosure`, `ClampStrip`, `Overlay`, `params` |
| `tools/render_story.py`, `render/` | Panterla-style renders: modes `stills`, `parts` (4:5) and `reel` (exploded turntable 9:16) from a temporary `Render` document; explode offsets in the script; re-render after model changes |
| `README.md`, `LICENSE`, `LICENSES/` | public description; CC BY-NC-SA 4.0 for own work, third-party licence texts |
| `export/step/zk-smc02_assembly.step` | whole visible assembly (third-party geometry inside, see LICENSE) |
| `export/step/*.step`, `export/stl/*.stl` | `Enclosure`, `Frame`, `ClampStrip` (the printed parts): STEP in model coordinates, STL in print orientation on Z 0; re-export after every geometry change (MeshPart LinearDeflection 0.01, Angular 0.1) |
| `docs/driver-board.md`, `docs/wiring-diagram.png`, `docs/photos/` | public build guide of the TMC2209 board (parts, wiring, checks, microsteps); the diagram is a copy of the governing article's `plots/wiring-diagram.png` (re-copy when it changes); photos EXIF-stripped |
| `reference/hardware/README.md` | fastener kits on hand (M2 brass, M3 nylon) with label photos |
| `reference/parts/tact_6x6x9.5_smt_olimex_T1102D.step` | tactile switch, OLIMEX KiCAD 3D models, Apache-2.0 |
| `reference/parts/JST_XH_S{2,4,6}B-XH-A_*_Horizontal.step` | JST XH headers, KiCad 3D library, CC-BY-SA 4.0 + library exception |
| `reference/local-only/` | git-ignored, never publish: official BTT TMC2209 V1.3 STEP (github.com/bigtreetech/BIGTREETECH-Stepper-Motor-Driver, no licence) |

## Knowledge base (read before electrical or layout decisions)

- The owner's Panterla knowledge base (private, outside this repo; location in the agent memory, never copy): `experiments/2026-11-27-tmc2209-step-dir-board/README.md`
  (governing article), `Manuals/motor-drivers/ZK/ZK-SMC02.pdf` (header pinout p. 5), `components/kingprint-tmc2209-v1.2.md`.
- ElectroCookie board CAD: `../electrocookie-protoboard-cad` (Mini 38.1 x 50.8 x 1.6, M2 at 31.8 x 44.5).
- Article facts: controller board ZK-SMC01-V3; link cable 1:1, PUL->STEP, DIR->DIR, DC+->VS, DC-->GND+EN; 24 V,
  1/8 step. The enclosure keeps the TMC2209 Vref trimmer and a GND point reachable and 24 V parts away from that
  opening. Still open there: VIO wire, ~100 uF on VS; each may add a part the enclosure must clear.

## Verified state (2026-11-28; +Z to the user, Z 0 = controller front face, origin = its hole-pattern centre)

- No stock ZK-SMC02 geometry in the model (removed 2026-11-28); its sizes live in `params` (`ov_*`, `cs_plate_t`).
- `FrontBoard`: controller plate `fb_w` x `fb_h` 69 x 36.2 (owner) x 1.6 (t assumed), holes 4.0 at 61.81 x 29.16 (caliper).
  `Board_Parts`: switches (OLIMEX STEP links), `Encoder`, `LED_CW/CCW`, `LCD`, `JST_Ctrl_6P` (back, to Z -7.7);
  positions from a rectified photo (+-0.3), heights unmeasured. Known: switch leads touch the LCD tab (0.34 mm3).
- `TMC_Board` (`App::Part`, static Placement Z -8.2, solder face to the controller, row J and plugs down):
  ElectroCookie Mini, `TMC2209_Module` (`App::Part`, own drawing of the BTT V1.3 after its official STEP
  `reference/local-only/BTT_TMC2209_V1.3.step`, git-ignored, no licence: local use only; map x_w = -1.27 - y_btt,
  y_w = 7.62 - x_btt, z_w = -14.10 - z_btt): PCB 1.76 Z -14.10..-12.34 with 19 holes, 17 headers + pins
  (owner removed the DIAG and VREF headers; INDEX ends on the protoboard face; leads trimmed to 1.5 over it, assumed), QFN 5 x 5 x 0.76 and SMD parts below, Vref trimmer 4.11 x 3.3 x 1.45
  0.26 from the VM/EN edge (-X; VM row at -Y) at (-19.68, -2.51). `TMC2209_Thermal_Pad` 2 (`hs_w`, `hs_pad_t`) +
  finned `TMC2209_Heatsink` 10 x 10 x 10 on the cooling pad 8.81 x 10.19 (BIQU manual) at (-10.8, -0.2), to Z -26.10;
  JST XH 4P/2P/6P in row H (edited: rear walls cut), six jumpers. Board
  spacing is fixed by the owner: never move the boards to suit printed parts; move `TMC_Board` if `fr_so`/`fr_t` change.
- `Frame` (print rear face down; point-symmetric: plate + TL/TR half + one 180 deg polar): C-plate the size of the
  board (`fr_hw`, `fr_hh` = cavity - `cs_clr`: 69 x 36.2) x `fr_t` 3 at Z -`case_depth` (15.86), open centre (Vref,
  heatsink), bottom notch `notch_l/r` for the JST plugs. Corner blocks from `fr_edge` 3.5 inside each board hole to
  the frame edges, `fr_so` - `neck_h` high (top Z -9.6). TL/BR posts `fr_boss_d` 6.4 to the board seat (Z -1.6) with
  pilots `fb_pilot_d` 2.5 to Z -9.0 for ISO 4762 M3 x `fb_scr_l` 8 from the board front (head Z 0..3, 6.4 engaged);
  TR/BL necks D5.2 (D1, 47 uF capacitor) with a 0.8 taper and D3.6 x 1.4 pins. ElectroCookie bosses 3.06 high:
  `ec_boss_d` 4.2 with through M2 pilots 1.7 at J1/A17 (kit pan-head M2 x 5, ISO 7045, 3.4 engaged), D3.2 with D2
  pins at A1/J17. Side teardrop pilots 1.7 x `fs_pilot_l` 5.2 (`td_angle` 80, tip +Z) in all four blocks at
  y +-14.58, axis `fs_z` 3.5 from the rear. Bed chamfer `cs_bed_ch`; no overhangs.
- `Enclosure` (print front face down; stock ZK-SMC02 size): bezel `fl_w` x `fl_h` 79 x 43 (manual), body `body_w` x
  `body_h` 70.8 x 38.7 (owner, stock body), cavity = board + `cs_clr` 0.1 (69.2 x 36.4): side walls `cs_wall` 0.8,
  top/bottom 1.15 (two perimeters, owner OK). Front plate `cs_plate_t` 1.806 from `ov_back`; window = overlay minus
  `ov_ledge` 3.0 (62.7 x 29.8, hides the overlay notches). Overlay `ov_w` x `ov_h` x `ov_t` 68.7 x 35.8 x 0.56
  (measured; Body `Overlay`, no lettering, `ov_*`) drops in from the rear behind the plate, located by the walls,
  held by the plate and the cap flanges. Top and bottom walls end at Z -7.9 (`cs_cut_pl`, 0.3 over the protoboard,
  which is 38.1 tall); bottom wall open over the plugs. Side walls: four teardrop holes 2.4 (tip -Z) at y +-14.58 for
  the frame screws (`Encl_Frame_Screw_Holes` + mirror). Bed chamfer 0.4; no overhangs.
- `Knob` (stock part, fit copy): stock exterior (D13.894, 15 ribs to D14.606, top chamfer 0.38), bottom `knob_gap`
  0.17 over `cs_front`; recess D7.6 over the EC11 bushing (+0.5), bore D6.1 to 0.3 over the shaft top, D-flat
  fill (one XZ profile `Knob_Flat_Profile`, 45 deg underside, gap = bore clearance; `knob_flat` derived) on the `Encoder` shaft flat (`enc_flat` 4.5 x `enc_flat_l` 7, assumed).
- `Button_CW` + link `Button_CCW` (static -13.97 in Y), `Button_RunStop` (flatter dome): stock caps, flange
  8.89 x 0.76 under the overlay back (`ov_z`), stem D5.588 through the D6.35 holes (0.38 gap), bore D3.8 resting on
  the plunger at `tact_h` 9.5 (assumed), apex Z 10.5 (1.2 proud of the front). Stock parts, fit copies.
- `ClampStrip` + link `ClampStrip_L` (180 deg about Z): one panel clamp strip per side wall, `st_w` x `st_l` x `st_t`
  37.6 x 23.6 x 2.4, front end on the panel back (`pn_t` 2 assumed), two slots `st_slot_w` 2.4 (+-`st_adj` 1.5 for
  the panel). The four frame screws ISO 7045 M2 x 8 (to buy) go strip > wall > frame block (4.7 engaged): they hold
  the frame and clamp the panel. Fit after the body is in the panel. Print flat, wall face down, bed chamfer.
- `check()` (12 bodies, 8 fasteners), `lint()` OK; `case()` OK on `pn_t`, `fb_w`, `body_w`, `st_adj` (2026-11-28),
  earlier on `fr_edge`, `neck_h`, `ec_boss_h`, `fb_scr_l`, `fb_pilot_d`, `td_angle` (angles with 'deg'), `fs_z`, `case_depth`, `ov_h`.

## Decisions

- 2026-11-28: knob, button caps and overlay plate are reused from the stock ZK-SMC02 (not printed); `Knob`,
  `Button_*`, `Overlay` are fit copies only, no per-part exports or part renders.

- 2026-11-28: the stock ZK driver board (motor output, current trimmer, S1-S3 DIP switches) is thrown away; only
  the ZK-SMC01-V3 controller board is used.

- 2026-11-27: both boards on one printed frame, all supports printed; standoff kits not used. TMC parts face the
  rear so the Vref trimmer stays reachable. Frame rear flush with the enclosure rear.
- 2026-11-28: overlay inserted from inside behind the front plate. Owner: no board tabs in the enclosure; the frame
  holds both boards. Owner: body compatible with the stock ZK-SMC02 cut-out (70.8 x 38.7, bezel 79 x 43), two-perimeter
  walls OK; a DIN 96x48 version may follow as a separate adapter. Integral snap latches rejected (they start in
  mid-air when printed face down): the frame screws also clamp the strips. Licence CC BY-NC-SA 4.0 (non-commercial); exports STEP + STL of the printed parts only.

## Open questions

0. Overlay hole offsets from its edges: the walls now locate it centred (0.25 per side); check on the first print.
0. Panel thickness (`pn_t`), stock cut-out size; LED height. DIN 96x48 adapter (92 x 45 cut-out) not modelled yet.
1. Caliper: tact switch height (`tact_h`), encoder shaft type and bushing height, P1/P2 height and X/Y, capacitor height, JST height, front component heights, board thickness, heatsink.
2. Coupons: M2 pilot 1.7 (also radial), M3 pilot 2.5, 0.8 wall with 0.1 board clearance.

## Starting a session

1. Read this file, the governing article and `../fdmkit/KNOWN_ISSUES.md`.
2. Answers go under Decisions, sizes into `params`, then native PartDesign. After each change: `check()`, save, commit.
3. Keep this file near 70 lines; replace outdated lines in "Verified state" instead of appending.
