[Home](../README.md) · [Build log](journey.md) · [Bench data](../bench/records/firmware.txt)

# Find the first check that failed

Remove the propellers. Unplug the flight battery. Keep the radio disarmed. If anything became hot or a wire melted, start with the first section, even if it now appears to work.

## Heat, smoke or a melted wire

Cut power if safe. Never touch a hot board or a damaged, smoking or swollen battery. Move people away and use local emergency procedures for a battery incident. Do not power up again just because something has cooled down. Replace damaged conductors and modules, inspect surrounding insulation and check polarity, continuity and voltage in isolation. Get experienced help if the cause is unclear.

[Our damaged sensor](../images/build/imu-damage.jpg) · [Safe power checks](02-wiring.md#5-check-the-power-board-by-itself)

## No USB port or “Failed to open serial port”

1. Unplug the flight pack. Close the configurator, serial monitors, browser port pickers and Python programs.
2. Compare the [port list](03-firmware.md#2-connect-from-ubuntu) before and after inserting USB. If nothing changes, try a proven **data cable** and another socket. That cable change restored my connection.
3. A device such as `/dev/ttyS0` may already exist without the drone. Pick the newly appearing port. If the name exists but opening fails, check the group using `ls -l /dev/ttyUSB0` with your actual name and compare with `id -nG`. Use the distribution's serial-access procedure. Do not make the port world-writable or run the GUI as root.
4. If a browser lists no ports but Linux sees a usable device, try the desktop Configurator or [Linux tools](../bench/README.md). They need exclusive access.

## Power light on, sensor missing

| Observation | What it rules in | What to check next |
| --- | --- | --- |
| Sensor LED on | Some power reaches the board | Voltage at VCC relative to GND and actual data communication |
| `NO_GYRO` | No usable gyro detected | With power off check SDA → 21, SCL → 22, common ground, header joints and correct supply. Check `get i2c` and try a known-good module. |
| `MPU6050/I2C` | Device detected | Check movement, orientation and a stable I²C count |
| `NO_BARO NO_MAG` only | Those sensors are absent | Expected here. No barometer or magnetometer was installed. |
| Error count keeps rising | Communication is unreliable | Stop and inspect leads, pull-ups, routing and bus speed. A stable count of 4 in one test is not a universal target. |

After a deliberate reboot I saw `SW_CPU_RESET` and a GPIO interrupt-service message. I checked that the board stayed connected, that settings survived and that measurements resumed. If it continuously reboots or loses the sensor, resolve that fault. A single boot message cannot establish the cause.

## Model turns on the wrong axis

Check **Setup**, where the model follows the sensor. The preview on **Receiver** responds to stick input. A flat frame can look level at several different sensor rotations. Lift one side, lift the nose and turn the frame flat. Correct orientation before calibrating level. [See all three movements](03-firmware.md#5-set-orientation-before-level-calibration).

## Sticks work but the motors are silent

Work from the radio toward the motor. Each success clears only one link.

| Link | Check | When it fails |
| --- | --- | --- |
| Receiver power | LED and live bar movement | Check the receiver supply. On our bench the VIN jumper also fed this branch. |
| PPM input | Throttle near 1000 down, AUX 1 low then high | Confirm PPM mode at both ends, signal on D35, channel map, SwA source and common ground. |
| Mode request | SwA enters the ARM range | Inspect Modes. The yellow marker alone does not prove the board armed. |
| Actual arming | The USB monitor observes the armed state and an output change | Read the flags below. Never bypass them. |
| ESC power | Battery present only in a prepared, propeller-free motor test | USB has no motor supply. Startup tones alone cannot confirm signal, endpoints or rotation. |
| Signal path | Slider number matches one physical motor | Check pin assignments, connector seating and returns. Swapping phase wires fixes direction only. |

### The arming flags I encountered

| Flag | Plain meaning and next check |
| --- | --- |
| `CLI` or `MSP` | A configuration session can inhibit arming. Exit and disconnect before the separate radio test. |
| `ARM_SWITCH` | The switch was high while another block existed. Return it to OFF, resolve the cause and start from low throttle. |
| `FAILSAFE RX_FAILSAFE` | Check receiver power, pairing, signal and protocol. In our build `0x6` combined these two bits. |
| `REBOOT_REQUIRED` | Save intentional changes and restart, then read status again. |
| `NO_GYRO` | Resolve the motion sensor fault first. |

The [recorded output](../bench/records/firmware.txt) includes examples of each. The [firmware source](https://github.com/rtlopez/esp-fc/blob/120a1a6edee4d197c7aaca386cef4ee2190be1b3/lib/Espfc/src/ModelConfig.h) defines these flags for this version.

## One motor behaves differently

- **Wrong location** — reconnect the correct ESC signal only after matching `get pin` to the [corner map](../README.md#motor-map).
- **Wrong rotation** — see [the motor test](05-motors.md). Remove power before swapping two phase leads.
- **Different start value** — read the complete motor labels and verify the ESC type, endpoints, friction and contacts. Compare [our two sets of measurements](../bench/records/starts.csv).
- **A motor twitches, stalls or heats up** — cut power. Inspect phase connections, winding damage, screw length, bearings and the ESC. Raising idle is a poor diagnostic.
- **The board stops booting with an ESC plugged in** — isolate it with all power removed. Check for an unwanted supply path or a pull-up on GPIO12 before reconnecting.
- **Works over USB but not from the pack** — inspect the regulated supply to VIN and receiver, ground, and voltage stability. Do not use a second supply to cover up a fault.

## Reporting a problem

Include your board and firmware version, which power sources were connected, the last successful check, the first failure and a clear photo of both ends of the relevant cable. Include only the necessary lines from `status` and `get pin`. Remove credentials, device identifiers and personal paths. Never demonstrate a fault with spinning propellers.
