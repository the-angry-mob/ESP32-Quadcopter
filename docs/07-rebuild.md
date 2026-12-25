[Home](../README.md) · [Previous](06-hover.md) · Chapter 7 of 7 · [Troubleshooting](troubleshooting.md)

# Transfer the build without losing the front

One of my rebuilds looked electrically identical. The receiver and gyro still worked. The motors stopped responding because a signal wire went back onto the wrong pin. This is the routine I wish I had used before pulling anything apart.

**[Print the two-page mounting guide](../reference/Quad-X-mounting-guide.pdf)**

## Before removing parts

1. Unplug the battery and USB. Remove all four propellers and loose hardware.
2. Put the nose between M4 and M2. Photograph the whole frame straight down, then both ESP32 headers. Take one close-up of the motion sensor and its wired edge.
3. Put a piece of tape on the upward-facing side of the MPU6050 and draw an arrow toward the nose. Record which edge has the wires. If it is mounted on edge, record its tilt too.
4. Label both ends of each signal cable and its ESC **M1–M4**. Keep motor phase connections in the tested order. Photograph power connectors before unplugging them.
5. If you can do a safe isolated USB check, privately save the settings from [the reference sheet](../reference/settings.md). Disconnect again before moving anything.

![Suggested top view of the frame with the verified corner numbers and rotations](../images/diagrams/Quad-X-layout.png)

## Rebuild from the inside out

| Component | What matters |
| --- | --- |
| Frame | Repeat the paper-circle clearance test. Replace cracked arms. Ensure each mount holds its shaft upright and the frame is rigid. |
| Power board | Keep solder pads insulated and plugs reachable. Support the connector so a battery tug cannot flex a solder joint. |
| ESP32 | USB can face whichever side is accessible. The external MPU6050 is the motion sensor. Keep the ESP32 antenna area, pins and underside clear of conductive hardware. |
| MPU6050 | Keep the same face up, wired edge, tilt and forward mark. Mount firmly near the center. The final module's exact pin-edge direction is not visible in my photos. |
| ESCs | One on each corresponding arm, with room for cooling. Secure wires clear of motors, edges and propellers. |
| Receiver | Mount away from power wiring and motors. Secure both antennas clear of the blades and conductive structure. |
| Battery | Use a solid, protected mounting surface. Center the mass over the intersection of the arms and secure the pack against shifting. |

If the sensor was already removed, **do not guess which edge was forward**. Fit it securely, mark the new nose and repeat the three-axis alignment check before any motor test.

## Recheck in this order

- [ ] Unpowered inspection, polarity and power isolation.
- [ ] USB-only gyro detection, axis check and level calibration.
- [ ] Receiver channels, switches and link-loss behavior.
- [ ] Propeller-free individual motor location and rotation.
- [ ] USB-only ANGLE correction direction, then standalone disarm verification with no blades.
- [ ] Clearance, balance and [preflight checklist](../reference/checklist.md).

A different frame can change stiffness, weight distribution and vibration. Even a previously successful setup deserves a fresh inspection.

[Back to the front page](../README.md)
