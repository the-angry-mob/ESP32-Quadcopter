[Home](../README.md) · [Previous](04-radio.md) · Chapter 5 of 7 · [Next — hover checks](06-hover.md)

# Make the number on the screen match the motor on the arm

> [!CAUTION]
> Remove **all four propellers**, retaining nuts and loose adapters first. Repair any damaged frame or mount. Secure the frame on a clear bench and keep people, tools and cables away from the shafts. Never hold a motor or the drone while a battery can power it.

## Read the settings before you touch a slider

Open the Motors tab on USB **without a flight battery**. These are the recorded settings for our conventional PWM controllers. Check your ESC manual for the right protocol and range before enabling any output.

| Setting | Value on my build | Meaning |
| --- | --- | --- |
| Mixer | Quad X, reversed off | The corner numbers in the diagram |
| Protocol | PWM, separate timing on, 50 Hz | One conventional signal period every 20 ms |
| MOTOR_STOP | Off | Motors can spin immediately on arming |
| Minimum command | 1000 µs | Disarmed output |
| Minimum throttle | 1070 µs early, 1080 µs later | Command floor while armed |
| Maximum throttle | 2000 µs | Top of the configured range |

![Earlier Motors screen showing Quad X, PWM at 50 Hz and 1070 minimum throttle](../images/setup/motors.png)

*Earlier configuration. Click [the later screenshot](../images/setup/idle.jpg) to see the change to 1080.*

## Four things that look like “motor calibration”

1. **Sensor calibration** tells the controller what level looks like. It has nothing to do with ESC endpoints.
2. **ESC endpoint calibration** teaches a compatible ESC what the low and high commands mean. It lives in the ESC. Startup music alone does not prove it happened. Some ESCs use fixed endpoints.
3. **First movement** is the first command at which you see a particular bare motor start. It can differ across motors.
4. **Armed idle** is the low command the controller sends once armed. Increasing it does not teach an ESC its endpoints.

The only identification on my ESCs was **30 A**. I could verify how they behaved, but I couldn't establish a model-specific calibration sequence. On a new build identify the ESC and follow its documented procedure before flight. Check the required endpoints, power sequence, confirmation tones and whether group calibration is supported. A guessed full-throttle startup can cause unexpected spin or enter programming mode. **Do not experiment with maximum slider values.** No script here calibrates an ESC.

## A separate, powered test

USB alone cannot power the motors on this build. The ESCs need their flight supply. The laptop and the PDB can also both try to feed the ESP32, which is a different problem.

**Only use the following Configurator test if the controller has a verified USB-only logic supply, the external VIN feed is disconnected and insulated, no ESC 5 V leads feed that rail, and the signal grounds remain connected.** Confirm no backfeed through the receiver or accessories. If unsure, stop and check the [power diagram](02-wiring.md). Do not parallel the two supplies.

1. Radio disarmed, throttle down. Double-check bare shafts. Start on USB alone. In **Motors**, check the individual sliders and Master are all at **1000** for this setup.
2. With the frame secure and hands clear, connect the correct ESC supply. Wait for normal initialization. Stop for unexpected movement, heat, odor or unusual repeated alerts. Keep the battery disconnect accessible.
3. Read the warning. Only enable the motor test control after physically confirming the props are off. Keep Master at minimum. The test can bypass normal arming protections.
4. Raise **only slider 1** slowly from minimum, just enough to establish smooth rotation. Return it to minimum immediately. Verify the rear-right motor was the only one to move. Use slow-motion video of startup if the direction is hard to see. Never touch a spinning shaft.
5. Repeat one slider at a time. If a motor stutters, fails to start in its expected low range or belongs to a different corner, stop. Do not keep adding throttle to find out why.
6. Return all sliders to minimum. Disable test mode. **Disconnect the flight battery first**, then USB. Wait for every shaft to stop before reaching into the frame. Unplugging USB alone may leave the motors powered.

| Slider | Correct motor | Rotation as you look down |
| --- | --- | --- |
| 1 | Rear right | Clockwise |
| 2 | Front right | Counterclockwise |
| 3 | Rear left | Counterclockwise |
| 4 | Front left | Clockwise |

**Wrong corner?** Check the thin ESC signal plug and output assignment. **Right corner, wrong direction?** With all power disconnected, swapping any two of the **three motor wires** on that ESC reverses a conventional brushless motor. Do not change the thick battery pair or the signal plug to reverse rotation. Repeat the individual test after the change.

## What the numbers taught me

These two runs were recorded with the propellers removed. The readings are slider commands in microseconds, estimated by watching for the first movement. The after-swap notes used shorthand such as “27” for 1027.

| Run | M1 | M2 | M3 | M4 | Latest start | Idle | Margin |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Before matching the motors | 1038 | 1026 | 1065 | 1068 | 1068 | 1070 | 2 |
| After matching the motors | 1039 | 1027 | 1065 | 1067 | 1067 | 1080 | 13 |

For the second run, `1080 − 1067 = 13 µs`. All four motors appeared smooth at 1080. The margin only describes these readings. It is not a recommended universal value. Repeat cold starts and check for stuttering, stopping or overheating. Do not rely on a single visual pass, and never increase idle to hide a mechanical or electrical fault.

**Ready for chapter 6** when each number, direction, start and stop is repeatable and every motor is securely mounted.

[Next — verify self-leveling and prepare for flight](06-hover.md)
