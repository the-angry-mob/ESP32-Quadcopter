[Home](../README.md) · [Previous](03-firmware.md) · Chapter 4 of 7 · [Next — motors](05-motors.md)

# Make SwA predictable

**Propellers off. No LiPo or ESC power.** Use the isolated receiver supply described in [the wiring guide](02-wiring.md). Moving SwA can arm the controller. Start with it off and the throttle fully down.

<img src="../images/build/flysky.jpg" alt="FlySky FS-i6X with its top-left SwA and SwB switches and throttle stick on the left" width="420">

I use the left stick for throttle. If your radio has another stick mode, identify the throttle by its bar before relying on these instructions.

## 1. Pair the receiver and select PPM

If the receiver already responds to the correct transmitter, skip binding. A solid LED is useful, but moving the expected bars is the real test.

1. For a new pair, use the matching [FlySky manuals](../reference/sources.md). On the FS-i6X, enter binding using the bind key at power-on. On the unpowered FS-iA6B the supplied bind plug goes into **B/VCC**. Use the specified receiver power contacts on another channel, with correct polarity. Keep motor power disconnected.
2. Check for a solid receiver LED after binding. Power down the receiver and remove the bind plug. Start normally with the transmitter on first, then the receiver.
3. On the FS-i6X, hold **OK** to enter the menu. Look under **System setup → RX setup → Output mode** and select **PPM**. Menu names vary by firmware. Hold **CANCEL** to save on this radio.
4. In Configurator → **Receiver**, choose **PPM/CPPM (single wire)** for this wiring and use the channel map **AETR1234**. Save, reconnect and confirm the settings persisted.

## 2. Give each switch a channel

Under **Functions setup → Aux. channels**, set channel 5 to **SwA** and channel 6 to **SwB**. Mine had been assigned to the two knobs. If you only see VRa and VRb, check that the model enables the physical switches in the radio's **Aux. switches** settings. Save, then verify the effect in **Receiver**.

| Move just this | What should change |
| --- | --- |
| Right stick sideways | Roll, channel 1 |
| Right stick forward and back | Pitch, channel 2 |
| Left stick down and up | Throttle, channel 3, about 1000 at the bottom |
| Left stick sideways | Yaw, channel 4 |
| SwA | AUX 1, channel 5, about 1000 off and 2000 on |
| SwB | AUX 2, channel 6 |

Make stick checks **disarmed** with no motor power. Center roll, pitch and yaw near 1500 and return throttle to the bottom. Check both the axis and the direction. Identify SwA OFF from the low reading, even if the lever looks different on your transmitter.

![Receiver tab with PPM/CPPM, AETR1234, throttle at 1000 and both auxiliary channels at 2000](../images/setup/receiver.png)

*This is an old diagnostic screenshot with both switches high. For startup, use AUX 1 low.*

## 3. Give the channels a job

This was my biggest radio misunderstanding. The Receiver page shows what the switch **sends**. The Modes page determines what it **does**.

In **Modes** add a range for each row below. Save and reopen it. In my pictured setup I wanted self-leveling whenever armed.

| Mode | Channel | Active range |
| --- | --- | ---: |
| ARM | AUX 1 | 1700–2100 |
| ANGLE | AUX 1 | 1700–2100 |

![Actual Modes screen showing both ARM and ANGLE assigned to AUX 1 in the same range](../images/setup/modes.png)

SwA requests both functions together. **SwB did not switch me between ANGLE and Acro in this configuration.** It moved AUX 2, which had no role in those two rows. A marker inside the range still cannot override an arming block. Return SwA to OFF after checking.

## 4. Decide what happens if the radio disappears

A **failsafe** is the response to losing control signal. My priority was preventing a flyaway. A disarm in the air means the craft falls. This setup does not land itself or return home.

<img src="../images/setup/failsafe.jpg" alt="FS-i6X failsafe screen showing channel 5 saved at minus 100 percent, with other channels still off at this stage" width="360">

*Halfway through setting the radio up. Only channel 5 is set in this picture. The minus sign matters.*

1. Open **RX setup → Failsafe**. Select an individual channel and press **OK**. Choose **ON**.
2. For channel **5**, put SwA in the position that produced AUX 1 around **1000**. Hold **CANCEL** to store it.
3. For channel **3**, put the throttle completely down, store it the same way and reopen the menu. On my standard mapping the low end is **−100%**. Verify the actual low values. Never assume that a displayed positive 100% means low.
4. Confirm that the settings persist. On this radio leaving a channel OFF can retain its last position. Do not rely on the “All channels” confirmation alone.

### Prove the result before powering any ESC

With the battery removed, all propellers off, motor power physically isolated and the receiver powered from a verified bench supply, observe what the flight controller receives. Keep the throttle down. Record the normal values first. In an isolated test with the arm channel high, interrupt the radio link using the manufacturer's loss-of-signal test procedure. Verify either a genuine receiver-loss indication with motor commands going to disarmed, or a valid low throttle and disarm command. A receiver can continue sending fallback PPM values even after losing the radio.

Make sure the controller **actually disarms** if it was armed, all commands return to the disarmed value, and reconnecting with SwA OFF never restarts it. Test in a state where Configurator is not masking arming. If you cannot verify that safely, have an experienced pilot perform the unpowered-output check with you. A disconnected receiver at startup and a successful SwA cycle are different tests from loss of signal while armed.

**Stop** for held-high throttle or arm, ambiguous results, automatic rearming or continued armed output. None of the Python helpers certifies failsafe behavior.

[Next — trace M1 through M4](05-motors.md)
