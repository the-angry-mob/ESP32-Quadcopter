[Home](../README.md) · [Previous](01-parts.md) · Chapter 2 of 7 · [Next — firmware](03-firmware.md)

# Wire one part at a time

> [!CAUTION]
> Remove the four propellers and loose nuts. Disconnect USB and the LiPo before moving wires, soldering or checking continuity. If you are new to battery wiring, have an experienced builder inspect the high-current joints and polarity before first power. A backwards battery connection can destroy the electronics instantly.

I started by confusing three jobs. The **power distribution board (PDB)** splits power. Its **regulator** makes the 5 V supply. An **ESC** uses battery power to turn one motor according to a small signal from the ESP32.

![Power diagram showing battery to PDB, raw pack voltage to ESCs, regulated 5 V to VIN and receiver, and 3.3 V to the MPU](../images/diagrams/power.png)

![Connection schematic with signal paths, voltage rails and common signal ground](../images/diagrams/wiring.svg)

## 1. Find the correct side of the ESP32

Face the metal shield towards you and turn the USB port **down**. The pins appear mirrored if you look at the back. That mattered when I flipped the board to make the USB port accessible.

![Classic 30 pin ESP32 with its USB port at the bottom and each signal pin marked](../images/diagrams/esp32-pins.png)

[See the actual board](../images/build/esp32.jpg) · [Check the firmware's pin definitions](https://github.com/rtlopez/esp-fc/blob/120a1a6edee4d197c7aaca386cef4ee2190be1b3/lib/Espfc/src/Target/TargetESP32.h)

These are the defaults for my ESP32 target. D27 means GPIO27, **never count to the 27th pin**. A previous configuration can change the assignments. Read `get pin` after installing ESP-FC and resolve any differences before connecting ESCs.

## 2. Start with the motion sensor

| MPU6050 label | ESP32 connection | Job |
| --- | --- | --- |
| VCC | 3V3 on this build | Sensor power |
| GND | GND | Common ground |
| SDA | D21 | Data |
| SCL | D22 | Clock |

The other pins were unused in my setup. Read the labels, even if your module looks identical. Use short, secure leads and keep the wires away from motor power wiring. Confirm the I²C pull-ups are compatible with 3.3 V. Secure the board on an insulating mount without putting pressure on tiny components.

![Earlier mounting of the blue sensor board with VCC, GND, SCL and SDA labels visible](../images/build/imu.jpg)

*This was an early mount. I later replaced the damaged module. Use the picture to read the labels, and verify your own orientation in [chapter 3](03-firmware.md).*

You can stop here and do the USB-only sensor checks in the next chapter before adding anything else.

## 3. Connect the receiver

Use the FS-iA6B port marked **PPM/CH1**. Find the signal, positive and negative symbols on your particular receiver. It is easy to turn the receiver around, so I avoid directions such as “top row.”

| Receiver contact | Destination |
| --- | --- |
| Signal on PPM/CH1 | D35, via a suitable logic-level converter if the output exceeds 3.3 V |
| Positive (+) | Verified regulated 5 V supply |
| Negative (−) | Common GND |

**Supply voltage and signal voltage are separate.** A receiver that takes 5 V can have a different output level. Verify the PPM high level from the specification or with suitable measuring equipment. A DC meter reading of a pulse train can hide its peak voltage. Do not put a 5 V signal into the ESP32. If the level is unknown, resolve it before connecting D35.

Secure the receiver away from the ESCs. Route both antennas outside the propeller paths and at least 1 cm away from conductive materials such as carbon or metal. See the [receiver manual](../reference/sources.md).

## 4. Match one ESC to each corner

| ESC signal | ESP32 | Firmware setting | Motor viewed from above |
| --- | --- | --- | --- |
| 1 | D27 | `pin_output_0` | Rear right |
| 2 | D25 | `pin_output_1` | Front right |
| 3 | D4 | `pin_output_2` | Rear left |
| 4 | D12 | `pin_output_3` | Front left |

**One counting trap** is that the software starts at output zero while the first physical motor is called M1. GPIO12 is also a startup pin on the classic ESP32. External pull-ups on it can prevent the board from booting. Investigate boot failures with power off before changing any assignments.

| Motor end | Control end |
| --- | --- |
| ![Three blue phase wires running from a yellow ESC toward a motor](../images/build/esc.jpg) | ![The thin plug on ESC 3 with its two outer contacts extended and the middle contact left unused](../images/build/signal-ground.jpg) |
| Three wires go out to the same motor. | I connected signal and ground individually. The center supply contact on mine stayed isolated. |

On **my** ESCs the two thick wires carried pack power. The thin connector had a signal, a ground and a center power contact. I used a regulated PDB, so I left the ESCs' individual 5 V outputs isolated. Check your ESC documentation. Wire colors and connector functions vary. Never tie multiple regulator outputs together.

A shared ground means the ESP32, receiver, sensor, ESC signal returns and PDB negative have the same electrical reference. Use a secure insulated distribution point. Motor current needs its own heavy return path to the PDB. Do not route it through the ESP32 ground header.

## 5. Check the power board by itself

| The board before soldering | The battery |
| --- | --- |
| ![Black PDB and separate yellow XT60 with different voltage pads](../images/build/power-board.jpg) | <img alt="Yellow Zippy Compact battery with yellow main connector and white balance plug" src="../images/build/battery.jpg" width="225"> |
| Find the 5 V and GND pads. The pack and 12 V pads are different. | The yellow plug carries pack power. Keep the smaller balance plug clear. |

1. **All power removed.** Confirm the board markings and connector polarity before soldering. Inspect the joints for strands or bridges. Keep the ESP32, receiver and ESCs disconnected from the power board for its first check.
2. **Continuity test with no power.** Black probe in COM, red in V/Ω. Choose the sound-wave symbol. Touch the two metal tips together to check the beep. Verify intended connections end to end. For a check across power and ground, a persistent near-zero reading needs investigation. A capacitor can cause a short initial beep. Silence alone proves very little if a probe missed its contact.
3. **Change the meter to DC volts** (V with a solid and dashed line). Keep the same probe sockets. With power still off, secure the black clip to GND and the red clip to the board's 5 V pad. Make sure they cannot slide together. Never put a meter in current mode across the supply.
4. **USB absent.** Use a suitable current-limited first connection and a known compatible pack. Read the display without handling the live board. Mine showed **+4.92 V**. Disconnect immediately for reversed polarity, unexpected voltage, heat, smell or a tripped limiter. Disconnect the pack before removing clips. Check the permitted voltage and current of your electronics. A good unloaded reading is only a first check.
5. With all power off, insulate, secure and strain-relieve each connection. Use the 5 V output for the board's verified 5 V input (VIN on mine) and receiver. Keep RAW battery voltage away from the ESP32. Add the ESCs only after the low-voltage checks.

## Which cable do I plug in?

| What I'm doing | USB | Flight battery | VIN and receiver |
| --- | --- | --- | --- |
| Moving wires or checking continuity | Out | Out | No supply |
| Configuring the ESP32 or testing the MPU | In | Out | Isolate the external 5 V feed from the board |
| Reading radio commands over USB | In | Out | Use a verified USB-only circuit powering the receiver without feeding the PDB or ESCs |
| Checking the PDB's regulated output in isolation | Out | Current-limited check only | Electronics disconnected |
| Later radio-controlled motor test with blades removed | Out | In for the test only | Verified regulated supply feeds VIN and receiver |

On my wiring, unplugging the VIN jumper also cut power to the receiver. Reconnecting it restored the readings. **That observation is specific to my wiring.** USB power can travel back through a shared supply. For a USB-only radio check, isolate the PDB's 5 V output from the logic circuit and use a board-documented USB-powered 5 V output with enough available current for the receiver. If you cannot verify the path, skip the live radio tools and use [offline replay](../bench/README.md). Never assume that VIN provides USB power on every board.

**Ready to continue** when you can account for every supply and return wire. Keep the propellers off.

[Next — install ESP-FC and make the model move correctly](03-firmware.md)
