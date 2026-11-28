# Driver board: build, wiring and checks

How to build the TMC2209 driver board that the ZK-SMC02 drives with STEP/DIR pulses, how to connect it, and how to
check it before and after the first power-on. Setting Vref and the ZK-SMC02 menu are in the main
[README](../README.md#setup).

![Wiring diagram](wiring-diagram.png)

Left: the component side with the parts. Right: the solder side with every wire, turned as in the back photo
(column 1 on the left).

| Component side | Solder side |
| --- | --- |
| ![Board, component side](photos/board-front-wired.jpg) | ![Board, solder side](photos/board-back-wired.jpg) |

## Parts

| Part | Qty | Notes |
| --- | --- | --- |
| ZK-SMC02 stepper controller | 1 | only its controller board (silkscreened ZK-SMC01-V3) is used; the stock driver board is removed |
| BIGTREETECH TMC2209 V1.3 module, with pin headers and a stick-on heatsink | 1 | standalone STEP/DIR mode, UART not used |
| ElectroCookie 1/4-size protoboard (Mini), 17 columns, rows A to J | 1 | each column has two strips, A-E and F-J |
| JST XH 2.54 mm right-angle headers: 4-pin, 2-pin, 6-pin | 1 each | motor, 24 V, link to the ZK-SMC02 |
| 6-wire JST XH cable, plugs at both ends, wired 1:1 | 1 | ZK-SMC02 external-driver header to the 6-pin header |
| NEMA 17 bipolar stepper with a 4-pin JST XH plug | 1 | tested with STEPPERONLINE 17HE08-1004S (1.0 A) |
| 24 V DC power supply | 1 | feeds both boards |
| Solid-core insulated hookup wire | 6 runs | 24-26 AWG for 24 V and GND, 28 AWG is enough for STEP and DIR |

No regulator and no capacitors are needed for the basic build.

## Board layout

Each column of the protoboard has two separate strips: rows A to E and rows F to J. Everything soldered into the
same strip is connected. All hole names below use the **component-side** letters. The letters printed on the solder
side run the other way (solder-side A is component-side J); the column numbers are the same on both sides.

| Part | Holes | Pins |
| --- | --- | --- |
| TMC2209 module, signal row | D1 to D8 | EN, MS1, MS2, RX, TX, CLK, STEP, DIR |
| TMC2209 module, power row | G1 to G8 | VS, GND, A2, A1, B1, B2, VIO, GND |
| Motor header (4-pin) | H3 to H6 | A2, A1, B1, B2 through the strips of columns 3 to 6 |
| 24 V header (2-pin) | H8, H9 | H8 GND (shares column 8 with the module GND), H9 +24 V |
| ZK header (6-pin) | H11 to H16 | GND, EN, DIR, PUL, DC-, DC+, in the same order as on the ZK-SMC02 |

The module sits with its Vref trimmer next to column 1. The free holes H1, I1 and J1 are on the VS strip, so they
carry 24 V: keep the probe and the screwdriver away from them when you set Vref.

Motor plug, H3 to H6 (17HE08-1004S colours): blue A-, black A+, green B+, red B-. H3-H4 is one coil and H5-H6 is
the other. With another motor, find the coil pairs with a meter (a pair reads a few ohms, two wires from different
coils read open).

## Wires

All wires run on the solder side, bent at 90 degrees, stripped only at the ends. A run may pass over other holes,
but it is soldered only at its two ends.

| No. | Run | Connects |
| --- | --- | --- |
| R | F1 to F9 | +24 V from the 2-pin header (H9) to VS (G1) |
| 1 | A1 to A15, then to F15 | module EN (D1) to ZK DC- (H15) = GND: the driver is always on (EN is active low) |
| 2 | B7 to B14, then to F14 | ZK PUL (H14) to module STEP (D7) |
| 3 | C8 to C13, then to F13 | ZK DIR (H13) to module DIR (D8) |
| 4 | G9 to G16 | ZK DC+ (H16) to +24 V: the ZK-SMC02 takes its supply through the cable |
| 5 | I8 to I15 | ZK DC- (H15) to GND (module G8 and 2-pin H8) |

Left unconnected:

- ZK GND (H11) and ZK EN (H12). The signal ground reaches the ZK-SMC02 through DC-.
- CLK: the TMC2209 falls back to its internal clock when no external clock is present (datasheet page 8). The
  datasheet recommends tying CLK to GND (page 74), but the board works without it.
- MS1 and MS2: open gives 1/8 step. RX and TX: UART is not used.
- VIO: see [Optional: VIO and finer microsteps](#optional-vio-and-finer-microsteps).

The SPREAD pin has an internal pull-down, so the driver starts in StealthChop, the quiet mode (datasheet page 9).

## Cable to the ZK-SMC02

The ZK-SMC02 controller board has a 6-pin header for an external driver: GND, EN, DIR, PUL, DC-, DC+. The 6-pin
header on the driver board has the same order, so the cable is 1:1: pin 1 to pin 1 and so on. DC+ and DC- are the
ZK-SMC02's own supply input (5 to 30 V), so the 24 V supply on the 2-pin header powers both boards.

![ZK-SMC01-V3 controller board, rear](photos/controller-back.jpg)

## Checks before the first power-on

Use a meter in continuity mode, with nothing plugged in.

Must beep:

| Between | Why |
| --- | --- |
| H9 and G1 | +24 V reaches VS (run R) |
| H16 and G1 | ZK DC+ reaches VS (run 4) |
| H8, G2, G8 and H15 | all grounds joined (run 5) |
| D1 and H15 | EN tied to GND (run 1) |
| D7 and H14 | STEP (run 2) |
| D8 and H13 | DIR (run 3) |

Must not beep:

| Between | Why |
| --- | --- |
| H9 and H8 | +24 V to GND short |
| Any two of H13, H14, H15 and H16 | neighbouring ZK signals shorted |
| G3, G4, G5 and G6 with each other | motor outputs shorted |
| Each wire with the strips it passes over | damaged insulation, for example where a hot iron touched a run |

Then check the motor coils at its plug: a few ohms within each pair, open between the pairs.

## First power-on

1. Leave the motor unplugged. Connect the cable and the 24 V supply and switch on.
2. The ZK-SMC02 display lights up. Touch the TMC2209 module: it must stay cold.
3. Set Vref (see the [README](../README.md#motor-current-vref)). Measure between the trimmer screw and GND (G2).
4. Switch off. Plug in the motor. Switch on again. Never plug or unplug the motor while the supply is on.
5. Set F-09 = 160 on the ZK-SMC02 and run the motor.

## Checks after the first run

- **Speed matches the display.** Set 80 rpm and count the revolutions for 30 s: there must be 40. If there are
  fewer, F-09 does not match the microstep setting, or the ZK-SMC02 cannot send pulses that fast.
- **Temperature.** After 15 minutes the module heatsink and the motor may be warm, not too hot to touch. If they
  are, lower Vref.
- **Missed steps.** Mark the shaft, run some cycles of the forward/reverse program and check that the mark comes
  back to the same place. If it drifts, raise Vref a little or lower the speed or the acceleration (F-12).
- **Click when it reverses.** See the [README](../README.md#if-the-motor-clicks-when-it-reverses).

## Optional: VIO and finer microsteps

With VIO open the board works, but this is outside the TMC2209 datasheet: VIO supplies the logic pins (page 10)
and the inputs must stay below VIO + 0.5 V (page 75). The fix is one wire, and it is also needed before you can
change the microstep setting.

1. Measure the "+5V" pin of the 4-pin UART header on the ZK-SMC01-V3 board (silkscreen "+5V TX RX GND"; the
   manual shows +3.3 V there). VIO accepts 3.0 to 5.25 V, so either is fine.
2. With the power off, run a wire from that pin to any free hole of the VIO strip (column 7, rows F to J).

The TMC2209 already moves the motor in 1/256 steps internally (MicroPlyer interpolation), so finer input steps do
not make it much quieter. They only make each pulse smaller. To change it, tie MS1 (column 2, rows A to E) and/or
MS2 (column 3, rows A to E) to the VIO strip with the power off, then set F-09 and the pulse counts to match:

| Microstep | MS1 | MS2 | F-09 | Pulses for 2 revolutions (F-02, F-04) | Pulse rate at 80 rpm |
| --- | --- | --- | --- | --- | --- |
| 1/8 (default) | open | open | 160 | 3200 | 2.1 kHz |
| 1/16 | VIO | VIO | 320 | 6400 | 4.3 kHz |
| 1/32 | VIO | open | 640 | 12800 | 8.5 kHz |
| 1/64 | open | VIO | 1280 | 25600 | 17 kHz |

The ZK-SMC02 manual does not give the maximum pulse rate. After a change, repeat the speed check above. If the
motor turns slower than the display shows, go back to a coarser step.

Bulk capacitor: the datasheet recommends about 100 uF on VS, close to the driver. The working build runs without
one; the ZK-SMC01-V3 board has a 47 uF capacitor at its own input.
