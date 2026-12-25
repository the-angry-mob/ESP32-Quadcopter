# I built a quadcopter around an ESP32

**It flew. It held a steady hover.** A few days earlier I was staring at a perfectly responsive 3D drone on my laptop while the four real motors sat completely still.

![My assembled black Quad X on the workbench with four gold motors, two-blade props and the FlySky radio](images/build/quad.jpg)

*The assembled quad on my workbench. The hover is my observation as the builder. The measurements below come from the bench.*

I started this project as a first-year engineering student. I had a soldering iron on loan, a pile of jumper wires and a question I kept asking in different ways. **How do I know which part is actually working?**

I began in November 2026 with Claude, exploring a printable frame and learning the basics, then moved to ChatGPT after the initial sensor and radio milestones. [Read the complete build history, including the original blue-frame photos](docs/journey.md). The camera and CAD concepts were exploratory; only the manual quadcopter hover is confirmed.

This is the guide I wanted then. It follows the signal from a switch on my FlySky radio all the way to four motor commands. Along the way I broke a sensor, printed a replacement arm, found a mismatched motor and used little Python programs to see what the controller was doing.

**[Start the build](docs/01-parts.md)** · [Wiring](docs/02-wiring.md) · [What broke](docs/troubleshooting.md) · [Replay the measurements](bench/README.md) · [Printable mounting guide](reference/Quad-X-mounting-guide.pdf)

> [!CAUTION]
> **Take all four propellers and loose nuts off before any bench work.** Disconnect the LiPo and USB before changing wires. Leave the flight pack physically disconnected for all Python checks. On this build a radio switch can arm the controller even over USB. Keep powered motor tests separate.

## The hardware in one minute

| Job | What I used |
| --- | --- |
| Read motion and compute corrections | Classic ESP32 development board running [ESP-FC v0.2.1](https://github.com/rtlopez/esp-fc/tree/120a1a6edee4d197c7aaca386cef4ee2190be1b3) and an external MPU6050 |
| Send commands from the ground | FlySky FS-i6X transmitter and FS-iA6B receiver using one PPM signal wire |
| Turn the motors | Four separate 30 A speed controllers (ESCs), conventional 50 Hz PWM and four matching A2212 motors |
| Carry the load | Quad X frame with printed arms, two 1045 and two 1045R propellers |
| Distribute power | Zippy Compact 2200 mAh LiPo and an XT60 power distribution board with a regulated 5 V output |
| Configure and observe | Ubuntu, Betaflight Configurator 10.10.0 and Python 3 |

**ESP-FC runs on the ESP32.** Betaflight Configurator is the desktop interface I used to talk to it. I did not write the flight firmware. This build uses manual throttle and ANGLE self-leveling. A steady hover still takes a pilot.

## Follow the build

Each chapter ends with a check. Stop at the first one that fails.

| Step | Open this guide | What you should be able to show |
| --- | --- | --- |
| 01 | [Choose parts and lay out the frame](docs/01-parts.md) | The propeller paths fit, and you can point to the front |
| 02 | [Wire the ESP32, sensor, receiver and ESCs](docs/02-wiring.md) | You can trace the battery, 5 V and 3.3 V paths separately |
| 03 | [Install ESP-FC and align the MPU6050](docs/03-firmware.md) | The model follows the physical frame on all three axes |
| 04 | [Bind the FlySky and verify loss of signal](docs/04-radio.md) | Each stick and switch moves its own channel, and you can verify link loss |
| 05 | [Check motor order, rotation and idle](docs/05-motors.md) | Each output controls the correct bare motor |
| 06 | [Check the correction direction and prepare for flight](docs/06-hover.md) | A tilted frame asks the lower side for more lift |
| 07 | [Move everything to a new frame](docs/07-rebuild.md) | You can repeat the checks after disturbing the wiring |

## The test that finally made sense to me

I raised the **left** side of the drone with the flight battery disconnected. The **right** side was now lower. If self-leveling was working, which motors would the ESP32 ask to speed up?

The answer was **M1 and M2**. The controller asked them for 1107 and 1105 microseconds. The left pair stayed at 1080. Then I tried the other three sides.

![Four top views showing the lower motor pair receiving larger commands in each tilt test](images/diagrams/tilt-results.png)

These are commands. The motors had no flight battery and stayed still. This let me check the direction of the correction without a spinning propeller. I still had to check the physical motor wiring separately.

**Try it without hardware.** From the project folder, run this with Python 3.9 or newer. No additional downloads or Python packages are needed after you have the project.

```bash
python3 bench/tools/replay.py
```

[See the original readings](bench/records/tilt.csv) · [Understand the calculation](bench/README.md) · [See the settings I recorded](reference/settings.md)

## What broke and what I learned

| What I saw | What I checked or changed |
| --- | --- |
| The gyro loop was set to 2000 Hz but ran at about 903 Hz | I compared `stats` before and after changing the I²C speed to 400 kHz. At that stage the measured rate reached 2000 Hz. I later ran the control loop at 1000 Hz. |
| The MPU lit up but the controller reported `NO_GYRO` | One module got dangerously hot and a wire melted. I stopped, replaced the damaged parts and checked detection again. An LED only tells part of the story. |
| A forward tilt looked like a roll | I corrected the sensor orientation before calibrating level. A level reading alone had fooled me. |
| The sticks moved on screen but the motors stayed silent | I separated receiver input, arming status, motor commands and ESC power into four checks. |
| All four motors spun counterclockwise | With all power off I swapped two of the three motor leads on M1 and M4, then checked each direction again with props removed. |
| Moving the ESP32 stopped the motors | One lead went back onto the wrong pin. Now I label both ends before unplugging anything. |
| M4 had a different KV rating | I replaced the odd motor. The spread in starting commands was still 40 µs afterwards. Matching labels alone could never tell me the idle setting. |
| My USB check stopped with `0x6` | The receiver had lost power. The ESP32 was still talking to the laptop. I checked the receiver supply and repeated the test. |

| A different motor on M4 | A broken mount on M2 |
| --- | --- |
| <img src="images/build/odd-motor.jpg" alt="The motor marked A2212/15T 930KV that I replaced" width="310"> | <img src="images/build/broken-arm.jpg" alt="The broken printed arm and detached motor mount, with the motor still attached by its wires" width="230"> |
| The one label I should have read sooner. | I printed and fitted a replacement arm before flight. |

[Full repair notes with photos](docs/troubleshooting.md) · [Build log](docs/journey.md)

## Motor map

Look straight down. The nose points away from you, between M4 and M2. The GPIO column comes from the [classic ESP32 target](https://github.com/rtlopez/esp-fc/blob/120a1a6edee4d197c7aaca386cef4ee2190be1b3/lib/Espfc/src/Target/TargetESP32.h). Compare `get pin` on your own board before connecting anything.

| Motor | Location | Signal pin | Spin from above | My prop label |
| --- | --- | --- | --- | --- |
| M4 | Front left | D12 | ↻ Clockwise | 1045R |
| M2 | Front right | D25 | ↺ Counterclockwise | 1045 |
| M3 | Rear left | D4 | ↺ Counterclockwise | 1045 |
| M1 | Rear right | D27 | ↻ Clockwise | 1045R |

The label convention can differ between propellers. Check the blade shape and the actual motor direction. [Open the illustrated map](images/diagrams/Quad-X-layout.png).

## Inside the repository

- [docs/](docs/README.md) contains the illustrated tutorials, build log and fault finder.
- [images/](images/README.md) contains the real build photos, screenshots and technical drawings.
- [bench/](bench/README.md) contains the Linux USB tools, recorded data, offline replay and simulated tests.
- [reference/](reference/README.md) contains the settings, printable layouts, parts references and a bench checklist.

[Browse every file and what it does](FILES.md) · [Firmware, manuals and credits](reference/sources.md)

Built and flown by [the-angry-mob](https://github.com/the-angry-mob). If you're stuck on a similar build, the most helpful thing you can share is **the last check that worked and the first one that failed**.
