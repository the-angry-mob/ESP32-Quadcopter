[Home](../README.md) · [Settings](../reference/settings.md) · [What went wrong](../docs/troubleshooting.md)

# Read the quad's motor commands

The safest first run uses saved numbers. The hardware tools are optional and specific to the ESP32 in this build. All paths below start at the root of the repository.

## No drone needed

Install Python 3.9 or later, download the complete project and run

```bash
python3 bench/tools/replay.py
```

This reads three small CSV files. It never imports the serial helper. You should see the **42 µs** and **40 µs** spreads, an OFF → ON → OFF switch cycle, and these ANGLE results.

| Raised edge | Roll | Pitch | M1 | M2 | M3 | M4 | Lower side minus upper side |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Flat | +0.5° | −0.4° | 1082 | 1080 | 1080 | 1080 | — |
| Left | +9.4° | −0.4° | 1107 | 1105 | 1080 | 1080 | +26.0 µs |
| Right | −11.8° | −0.6° | 1080 | 1080 | 1116 | 1112 | +34.0 µs |
| Rear | +1.0° | +16.1° | 1080 | 1134 | 1080 | 1128 | +51.0 µs |
| Front | +0.1° | −15.4° | 1127 | 1080 | 1128 | 1080 | +47.5 µs |

For **left up**, the right pair averages `(1107 + 1105) / 2 = 1106`. The left pair averages `1080`. The difference is **+26 µs**. The correction points in the expected direction. A larger difference in another pose may simply mean the frame was tilted farther.

![Top-down view of the four recorded corrections](../images/diagrams/tilt-results.png)

### How to read the files

| Data | Origin |
| --- | --- |
| [starts.csv](records/starts.csv) | First visible movement without blades in two manual tests. The second run expands shorthand such as 39 to 1039. |
| [usb-switch.csv](records/usb-switch.csv) | Earlier SwA test at 1070 idle. Outputs are commands, even though the battery was out. |
| [tilt.csv](records/tilt.csv) | Later summary at 1080 idle. Each row lists the edge that was raised. The stationary row is a reference. |
| [firmware.txt](records/firmware.txt) | Selected readings across several days. These are excerpts, not a configuration file. |

These files transcribe the displayed summaries. There is no raw time series. The offline replay compares the displayed medians. The live tool takes the median of sample-by-sample differences, which in general need not equal the difference of medians. They agree on this recorded set.

## Optional live readings on Linux

> [!WARNING]
> **Remove the propellers and all loose nuts. Physically unplug the flight battery and move it away. No ESC power, external supply or backfeed path.** Leave the pack disconnected for the whole session. The programs cannot see the battery or blades, and they cannot switch off the drone. Opening a serial port may reset the ESP32.

The tools were adapted from the ones used during the build. The versions here share one serial reader and have been tested against simulated device responses. The recorded runs came from the original bench versions.

### Requirements

- Linux, Python 3.9+ and standard-library modules only. No pip packages, network service, administrator privileges or background daemon.
- The expected board is classic ESP32 running ESP-FC 0.2.1 with MSP API 1.43. The target and API check is **not** a guarantee of the firmware version. Check `version` in the CLI first.
- Expected profile for these tools is four Quad X outputs, normal direction, separate 50 Hz PWM, motor stop off, minimum command 1000, maximum 2000. The tilt test also expects the recorded idle of 1080, ANGLE and arming on AUX 1. **Do not change a safe configuration just to satisfy a script.**
- For radio checks the receiver must be safely powered in your USB-only circuit. [Trace the power path first](../docs/02-wiring.md#which-cable-do-i-plug-in). Skip the live tests if isolation is uncertain.

### Procedure

1. Put the frame flat with the nose away. Start with USB unplugged. Close Configurator, any browser port picker and any serial monitor.
2. Choose **one** command below. Read its prompts, then type `yes` only once the actual conditions are met.
3. Plug in **only the ESP32 USB data cable** when prompted. The program watches for a new `ttyUSB` or `ttyACM` device for up to 30 seconds. Do not connect other serial devices.
4. On any warning, unexpected sound or interruption, **SwA OFF, throttle down**. Keep the pack out. Disconnect USB. Closing Python cannot disarm the board.
5. After the test, confirm SwA OFF and disconnect USB before the next command. Do not attach a battery to make a USB test pass.

| Order | Command | What you do |
| --- | --- | --- |
| 1 | `python3 bench/tools/drone_check.py` | Transmitter off. Follow the flat, left, rear and turn prompts. The board must remain disarmed. Receiver loss is expected with the radio off. |
| 2 | `python3 bench/tools/swa_check.py` | Radio on, SwA OFF, throttle down, sticks centered. Only at the prompt, move SwA ON for one second and OFF. This arms the board. |
| 3 | `python3 bench/tools/tilt_check.py` | Radio on, same start. Only when asked, turn SwA ON and gently raise each prompted edge about 15°. Keep the USB cable slack. Turn SwA OFF when prompted or immediately if anything seems wrong. |

A signal such as `1080` is a pulse width in microseconds. These tools cannot measure rotation, speed, thrust, ESC learning, failsafe reliability or stability in the air. The tilt tool reports `expected`, `unclear` or `OPPOSITE`. Any unclear or reversed result needs inspection. The reporting threshold in code is a consistency check, not a flight tuning target.

### What is sent over USB?

[The serial reader](tools/msp.py) permits only empty MSPv1 read requests. Each request is the byte sequence `$M<`, a zero payload length, the query ID and the checksum. It contains no motor, RC override, settings, EEPROM or reboot commands. The radio operator can still arm the controller. The format was checked against [the firmware's MSP processor](https://github.com/rtlopez/esp-fc/blob/120a1a6edee4d197c7aaca386cef4ee2190be1b3/lib/Espfc/src/Msp/MspProcessor.h).

| Query IDs | Data |
| --- | --- |
| 1, 4 | API version, board identification |
| 36, 42, 90, 131 | Features, mixer, advanced settings, motor configuration |
| 101, 104, 105, 108 | Status, requested motor outputs, radio channels, attitude |

### Test the tools without hardware

```bash
python3 -B -m unittest discover -s bench/tests -v
```

The Linux tests simulate fragmented USB replies, invalid data, a good run, missing gyro, incorrect idle, blocked receiver, changing I²C count, high throttle, inactive ANGLE, mixed and reversed outputs. They also reject every MSP query ID outside the allowlist. They never open a real serial device.
