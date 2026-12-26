[Home](../README.md) · [Previous](02-wiring.md) · Chapter 3 of 7 · [Next — FlySky](04-radio.md)

# Make the model follow your hand

**USB only. Flight pack unplugged, propellers off, ESC power isolated.** Start with just the ESP32. Once the firmware is installed, disconnect USB before adding the MPU6050.

## 1. Install the firmware once

Already seeing `ESPF ESP32 v0.2.1` in the CLI? Skip flashing. Save your working settings before experimenting. Flashing can erase them.

1. Download the [included classic ESP32 v0.2.1 archive](../firmware/espfc_v0.2.1_esp32_0x00.bin.zip) or get the same package from [ESP-FC releases](https://github.com/rtlopez/esp-fc/releases/tag/v0.2.1). Match the chip on the board. The other targets have different images.
2. Extract the release. Read the [flashing instructions for the version I used](https://github.com/rtlopez/esp-fc/blob/120a1a6edee4d197c7aaca386cef4ee2190be1b3/README.md#flashing). For that release's combined ESP32 image, open [Espressif's web flasher](https://espressif.github.io/esptool-js/) in a Web Serial capable browser. Close any program already using the port.
3. Choose **Connect**, select the board's port, add the combined firmware file at **0x00**, then **Program**. Use this offset only for the matching combined image. If the package has multiple binaries, follow its own address map.
4. When programming completes, disconnect the flasher, unplug USB, connect the sensor as shown in [chapter 2](02-wiring.md) and reconnect USB. Keep the frame level and still.

![Flashing workflow for the combined firmware image](../images/diagrams/flashing.svg)

[Archive verification and upstream license](../firmware/README.md).

## 2. Connect from Ubuntu

I used [Betaflight Configurator 10.10.0](https://github.com/betaflight/betaflight-configurator/releases/tag/10.10.0). In **Options** I disabled Advanced CLI AutoComplete and Auto-Connect, then enabled Show all serial devices. These are the settings in [the ESP-FC setup guide](https://github.com/rtlopez/esp-fc/blob/120a1a6edee4d197c7aaca386cef4ee2190be1b3/docs/setup.md). Select the port that appears when the board is plugged in, then **Connect** at 115200.

To identify the port, run the following once without the board and once after plugging it in.

```bash
find /dev -maxdepth 1 \( -name 'ttyUSB*' -o -name 'ttyACM*' \) -print
```

Mine appeared as `/dev/ttyUSB0`. When I tried `ls /dev/ttyUSB* /dev/ttyACM*` in zsh, an unmatched wildcard stopped the command. An empty result in both runs is a reason to try a known data cable. A charge-only cable may still light the board.

## 3. Establish the baseline

Open **CLI**, enter these **one line at a time**, and save the output locally. Keep a full `dump` private until you have checked it for personal data, including network credentials.

```text
version
status
get pin
get i2c
get gyro_align
get pid_sync
stats
```

- My version line began `ESPF ESP32 v0.2.1 120a1a6`. A Betaflight-style version in the GUI is not proof that stock Betaflight is installed.
- For this build `devices` should include `MPU6050/I2C`. `NO_BARO` and `NO_MAG` were expected because I had no barometer or compass. `NO_GYRO` means stop.
- I saw `CLI MSP` while working in the configurator. They are arming blocks associated with that session. Leave the CLI and disconnect the configurator for separate radio tests. Do not disable those protections.
- Verify `pin_i2c_sda 21` and `pin_i2c_scl 22` and compare the other pins with [the wiring table](02-wiring.md).

## 4. Why I checked both status and stats

At one stage `status` listed a 2000 Hz loop while `stats` showed the gyro task running at about 903 Hz. Here is what changed during **that** comparison.

| From `stats` | Before | After setting I²C to 400 kHz |
| --- | ---: | ---: |
| Gyro read task | 903 Hz | 2000 Hz |
| Time per gyro read | 861 µs | 197 µs |
| CPU 0 load | 99.7% | 54.2% |
| Total reported load | 95.3% | 47.1% |

For this board and MPU, the CLI sequence I used was

```text
set i2c_speed 400
save
reboot
```

Reconnect and read `get i2c_speed`, `status` and `stats` again. A setting is only useful if it survives a restart **and** the sensor remains reliable. I also removed the breadboard while diagnosing early problems, so I cannot credit a single change for every improvement.

I later ran the gyro at **2 kHz** and the control loop and mixer at **1 kHz**. Those are different tasks. The ESCs still received **50 Hz** signals. Check the [timeline of settings](../reference/settings.md) before comparing logs from different days.

## 5. Set orientation before level calibration

Open **Setup**. Stand behind M3 and M1 with M4 and M2 farther away. Ignore the virtual camera angle and watch the nose and the two sides.

| Your movement | The on-screen model should… |
| --- | --- |
| Lift both left motors slightly | Lift its left side |
| Lift the front edge | Raise its nose |
| Turn the frame clockwise while keeping it flat | Turn its nose right when viewed from above |

If a nose movement rolls the model, the axes are mixed. Find the sensor orientation under **Configuration → Sensor Alignment**. Inspect how the module is physically mounted and select the rotation that matches. Read back `get gyro_align` after a save and restart. A module mounted on its edge may require a different physical mount or custom alignment. Do not copy an old `CW180` value from my experiments.

Once all three motions match, place the **frame** flat and still, click **Calibrate Accelerometer** and wait. Tilt it, return to level and check again. Repeat this process after changing the sensor or its mounting.

**Ready for the radio** when the gyro is detected, the model moves correctly, and the I²C error counter stays steady through movement. Our last test stayed at 4. Any increase deserves investigation. The [optional attitude tool](../bench/README.md) also checks motor settings, so use it after chapter 5.

[Next — make the switches predictable](04-radio.md)
