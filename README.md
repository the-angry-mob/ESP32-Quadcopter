# ESP32 Quadcopter — Build Guide

Build a manually controlled Quad X using a classic ESP32 development board, an MPU6050 motion sensor, four ESCs and a FlySky radio. This guide covers the hardware, wiring, firmware installation, configuration and checks used on the pictured project.

![Assembled quadcopter on the workbench](images/build/quad.jpg)

[Parts](#1-parts-list) · [Wiring](#2-wiring) · [Firmware](#3-install-the-firmware) · [Configuration](#4-configure-the-flight-controller) · [Motor layout](#5-motor-layout) · [Checklist](#6-before-flight) · [Troubleshooting](#troubleshooting)

> [!CAUTION]
> Remove all propellers, loose nuts and adapters before bench work. Disconnect the flight battery and USB before changing wiring. Keep motor power isolated while configuring the electronics. Verify voltage, polarity, signal levels and failsafe before using the aircraft. Follow local flight rules and test only in an appropriate authorized area.

## 1. Parts list
jhg
| Qty | Component | Used in this build |
| ---: | --- | --- |
| 1 | Flight controller | Classic ESP32 WROOM development board, 30 pins |
| 1 | Motion sensor | MPU6050 breakout, I²C |
| 1 + 1 | Radio | FlySky FS-i6X and FS-iA6B receiver |
| 4 | Motors | Matching A2212 brushless motors |
| 4 | ESCs | 30 A, conventional PWM |
| 1 | Power distribution | XT60 PDB with regulated 5 V output |
| 1 | Battery | Zippy Compact 2200 mAh LiPo |
| 4 | Propellers | 2 × 1045 and 2 × 1045R |
| 1 | Airframe | Quad X frame with printed arms and mounts |

You will also need a multimeter, soldering tools, insulated connections, a USB data cable, a compatible balance charger, appropriate fasteners and eye protection. Confirm voltage/current ratings and propeller clearance for your own components.

**Full instructions:** [Parts, tools and airframe assembly](docs/01-parts.md).

## 2. Wiring

The ESP32 receives motion information over I²C and radio commands over PPM. It sends one PWM signal to each ESC. The PDB distributes battery power to the ESCs and provides regulated 5 V to the flight controller and receiver. The MPU6050 takes 3.3 V.

![Connection schematic: ESP32, MPU6050, PPM receiver and four ESC signals](images/diagrams/wiring.svg)

| Connection | ESP32 pin |
| --- | --- |
| MPU6050 SDA / SCL | GPIO21 / GPIO22 |
| MPU6050 VCC / GND | 3V3 / GND |
| FlySky PPM signal | GPIO35 (3.3 V logic; verify level) |
| ESC 1 / 2 / 3 / 4 signal | GPIO27 / GPIO25 / GPIO4 / GPIO12 |
| Regulated 5 V / common ground | VIN / GND (verify board requirements) |

![ESP32 header pin map](images/diagrams/esp32-pins.png)

![Separate battery, regulated 5 V and 3.3 V power paths](images/diagrams/power.png)

Use common signal ground. Do not route motor current through the ESP32. Keep individual ESC regulator outputs isolated, and never connect raw pack voltage to VIN. Verify the receiver signal level and the exact ESP32 header labels, especially if you use another revision.

**Full instructions:** [Wiring, component photos and electrical checks](docs/02-wiring.md).

## 3. Install the firmware

This build uses [ESP-FC v0.2.1 by rtlopez](https://github.com/rtlopez/esp-fc/releases/tag/v0.2.1), not stock Betaflight firmware. The desktop configuration interface is [Betaflight Configurator 10.10.0](https://github.com/betaflight/betaflight-configurator/releases/tag/10.10.0).

1. Download the [ESP32 firmware archive](firmware/espfc_v0.2.1_esp32_0x00.bin.zip) from this repository, or the same named release from upstream. Extract `firmware_0x00.bin`. Use the classic ESP32 target only.
2. Connect the ESP32 by USB, with motor power and the flight pack disconnected. If ESP-FC is already installed, save your settings and skip flashing.
3. Open [Espressif ESP Tool](https://espressif.github.io/esptool-js/) in a Web Serial-capable browser. Close any other serial application and select **Connect**.
4. Select the board's serial port. Add the extracted combined binary at flash address **0x00** and choose **Program**. This address applies to the supplied combined image, not arbitrary firmware files.
5. When programming finishes, disconnect and power-cycle the board.

![Illustrated firmware installation workflow](images/diagrams/flashing.svg)

The [firmware directory](firmware/README.md) includes the archive checksum, exact upstream version and original license.

**Full instructions:** [Flashing, USB connection and sensor checks](docs/03-firmware.md).

## 4. Configure the flight controller

Use USB with the flight battery removed. In Betaflight Configurator, select the correct serial port. Check `version`, `status`, `get pin` and `stats` in the CLI before using the recorded settings on another board.

### Motion sensor
- Detect the MPU6050 and confirm the I²C pins match the wiring.
- In Setup, check that the 3D model follows roll, pitch and yaw correctly. Correct the physical sensor alignment before calibrating the accelerometer.
- Set the frame flat and still when calibrating. Repeat alignment checks whenever the sensor is moved or flipped.

[Sensor setup and troubleshooting](docs/03-firmware.md).

### Radio
- Bind the receiver according to the FlySky manual; choose PPM output and the matching Receiver configuration.
- Use the Receiver tab to identify the sticks and auxiliary channels. In this setup SwA moves AUX 1 and SwB moves AUX 2.
- Configure ARM and ANGLE in the Modes tab. Verify the actual low and high positions, and the response to loss of signal with the motor supply isolated.

| Receiver | Modes |
| --- | --- |
| ![Receiver configuration](images/setup/receiver.png) | ![ARM and ANGLE configuration](images/setup/modes.png) |

**Full instructions:** [Radio, switches and failsafe](docs/04-radio.md). [Recorded settings](reference/settings.md).

## 5. Motor layout

Look down on the quad, nose facing away from you.

![Quad X motor placement and direction](images/diagrams/Quad-X-layout.png)

| Motor | Position | Signal | Rotation from above |
| --- | --- | --- | --- |
| M4 | Front left | GPIO12 | CW |
| M2 | Front right | GPIO25 | CCW |
| M3 | Rear left | GPIO4 | CCW |
| M1 | Rear right | GPIO27 | CW |

Compare the mixer and output protocol with your ESC documentation. Check the actual motor assignments and directions independently of the model preview. Do not attach propellers until the checks in the motor chapter and preflight checklist are complete.

**Full instructions:** [Motor settings, ESC calibration precautions and rotation checks](docs/05-motors.md).

## 6. Before flight

1. Review the [preflight checklist](reference/checklist.md) and inspect the frame, connectors, wiring and battery.
2. Verify sensor alignment, receiver channel behavior and loss-of-signal response with motor power isolated.
3. Complete the motor checks with all propellers removed and separately confirm standalone power.
4. With power disconnected, check the propeller pairings, rotation, retention and clearance.
5. Have an experienced pilot inspect the build before flying in an appropriate authorized area.

[Self-leveling and first hover](docs/06-hover.md) · [Rebuilding on another chassis](docs/07-rebuild.md) · [Printable layout](reference/Quad-X-mounting-guide.pdf)

## Troubleshooting

| Symptom | Where to start |
| --- | --- |
| Sensor lights but `NO_GYRO` appears | [Sensor detection](docs/03-firmware.md) |
| Model tilts on the wrong axis | [Sensor alignment](docs/03-firmware.md#5-set-orientation-before-level-calibration) |
| Radio moves in Configurator but motors do not | [Signal, arming and motor checks](docs/troubleshooting.md) |
| Motor starts late or spins the wrong way | [Motor configuration](docs/05-motors.md) |
| Board stops communicating | [USB and firmware chapter](docs/03-firmware.md) |

[Complete troubleshooting guide](docs/troubleshooting.md). The [build log](docs/journey.md) documents the real repairs and the reported first steady hover, separately from the tutorial.

## Repository contents

- [docs/](docs/README.md): seven detailed chapters, troubleshooting and build log.
- [firmware/](firmware/README.md): ESP-FC v0.2.1 archive, checksum and upstream license.
- [images/](images/README.md): build photos, wiring drawings and configuration screenshots.
- [reference/](reference/README.md): recorded settings, checklist, printable mounting guide and sources.
- [bench/](bench/README.md): recorded measurements, offline replay and diagnostic notes.

For the full file list, see [FILES.md](FILES.md).

**Credits:** ESP-FC belongs to [rtlopez and contributors](https://github.com/rtlopez/esp-fc); Betaflight Configurator and Espressif tools retain their respective licenses. [Sources and credits](reference/sources.md).
