[Home](../README.md) · [Previous](05-motors.md) · Chapter 6 of 7 · [Next — rebuild](07-rebuild.md)

# How I checked self-leveling before trusting it

A correct 3D preview tells me the **sensor** is oriented correctly. A correct motor test tells me the **wiring** reaches the right corners. I still wanted to know whether ANGLE mode was asking the right side to lift.

## 1. Read the correction without motor power

[Start with the offline replay](../bench/README.md). If your setup matches the documented bench profile, the optional USB-only tilt tool reads the same kind of data. **Never perform a hand tilt with the flight battery connected.**

- Raise the left edge. The right pair, M1 and M2, should receive larger commands.
- Raise the right edge. The left pair, M3 and M4, should receive larger commands.
- Raise the rear edge. The front pair, M4 and M2, should receive larger commands.
- Raise the front edge. The rear pair, M3 and M1, should receive larger commands.

![The four ANGLE measurements in the physical Quad X layout](../images/diagrams/tilt-results.png)

**Why the other side?** Imagine lifting the left side of a tray. The right side is now lower. Lifting the right side is how you bring the tray back to level.

In my test all four directions matched and the controller returned to four commands of 1000 when I switched SwA off. A controller can still be wired to the wrong motor. That is why [the individual motor test](05-motors.md) matters.

## 2. Verify that the drone works without a laptop

After disconnecting all power, restore the verified regulated supply to VIN for standalone use. Secure all connectors. Keep USB out and **every propeller off**. Do this only after checking failsafe and completing the physical inspections.

On a clear bench with the complete frame secured, radio on, SwA OFF and throttle down, use the flight battery only. Verify the receiver is linked, there is no unexpected motion and the board finishes starting on a level surface. From a safe distance, briefly verify that SwA at low throttle gives the expected idle and that switching OFF stops all motors. Never raise throttle for this check. Disconnect the battery before handling. If anything behaves differently from the USB checks, troubleshoot the standalone power path.

## 3. Propellers are last

**Battery and USB out.** Look down from above, with the nose away from you. My front pair turn towards each other at the front of the drone.

| | Left side | Right side |
| --- | --- | --- |
| Front | M4 · clockwise · 1045R | M2 · counterclockwise · 1045 |
| Rear | M3 · counterclockwise · 1045 | M1 · clockwise · 1045R |

Check the manufacturer's intended upper face. With a blade pointing forward, the thicker rounded edge should face **right** for clockwise rotation and **left** for counterclockwise rotation. The thinner edge trails. Check from above. A suffix alone can be misleading. Use the right adapters and fasteners for each hub. Replace any damaged propeller. Check the complete swept area by hand with all power removed.

[Printable placement map](../reference/Quad-X-mounting-guide.pdf) · [Blade shape reference](https://ardupilot.org/copter/docs/connect-escs-and-motors.html#recognizing-clockwise-and-counterclockwise-propellers)

## 4. Before attempting a hover

Use the [checklist](../reference/checklist.md). Get an experienced pilot to inspect the finished build. Confirm local permissions and use an appropriate open, clear, authorized flight area with people well away. No powered propeller tests on a desk, in a classroom or in your hand.

ANGLE helps level the aircraft. It has no position or altitude hold in this setup. Start with a brief, low hover only after completing the checks. Keep the landing area clear. A steady hover is a first milestone, not proof of flight endurance, range or tune quality.

| Symptom | What to check once safely landed, disarmed and unplugged |
| --- | --- |
| Immediately tips to one side | Stop the attempt. Check actual corner numbers, spin directions, propeller pairs and sensor alignment before another attempt. |
| Shakes or oscillates | Inspect arms, propellers, bearings, motor mounts, sensor mounting and loose cables. Investigate the tune only after mechanical faults are ruled out. |
| Drifts | Check frame level, balance, stick centers and wind. ANGLE alone does not lock position. |
| Turns without a yaw command | Check yaw input, motor rotation, propeller direction and mechanical drag. |
| One motor sounds different or starts late | Inspect connectors, windings and screws. Review the ESC documentation and repeat the prop-free checks. |

**My outcome** was a steady hover. I did not record an instrumented endurance, thrust, range or payload test.

[Next — move everything to another chassis](07-rebuild.md)
