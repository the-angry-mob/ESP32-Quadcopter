[Home](../README.md) · Chapter 1 of 7 · [Next — wiring](02-wiring.md)

# Start with the frame and the parts

Put the frame on the table with its nose pointing away from you. A piece of tape that says **FRONT** between the two far arms saves a surprising amount of confusion. Leave the battery, USB cable and propellers separate.

| The airframe with its four ESCs | The first sensor and radio circuit |
| --- | --- |
| ![Four gold motors and four yellow speed controllers on the open black frame](../images/build/open-frame.jpg) | ![Receiver, blue MPU6050 module and ESP32 together on a table](../images/build/first-circuit.jpg) |

The left picture shows what carries the drone. The right picture shows what tells it how to move. You can learn most of the right half with the left half disconnected.

## Parts I used

| Qty | Part | How to recognize it and what to verify |
| ---: | --- | --- |
| 1 | Classic ESP32 WROOM development board | Mine has 15 pins down each side and USB‑C. Confirm your exact board's pin labels and power circuit. S2, S3 and C3 boards have different targets. |
| 1 | MPU6050 breakout | Small blue board with VCC, GND, SCL and SDA. Ours worked from 3.3 V. Check the regulator and pull-ups on your version. |
| 1 + 1 | FlySky FS-i6X radio and FS-iA6B receiver | The radio stays in your hands. The receiver with two antennas rides on the frame. I used PPM/CH1. |
| 4 | A2212 brushless motors | Match the full model, winding and KV rating on all four. My early photos include both a 1000 KV marking and the odd 930 KV motor. |
| 4 | 30 A electronic speed controllers | Yellow heat-shrink, three motor leads, two thick power leads and a thin control plug. Only the 30 A marking was identifiable. Check supported input voltage and PWM range on yours. |
| 1 | Power distribution board with XT60 and regulator | The black board splits the incoming power. The regulated pad marked 5 V supplies the electronics. A plain distribution board may have no regulator. |
| 1 | Zippy Compact 2200 mAh LiPo and compatible balance charger | Check the actual cell count, connector polarity and charged voltage against every part on pack power. Capacity alone cannot tell you the voltage. |
| 2 + 2 | 1045 and 1045R propellers | Nominal 10-inch diameter, 4.5-inch pitch, two opposite directions. Check the motor manufacturer's load data for the actual pack and prop combination. |
| 1 set | Quad X chassis, fasteners, standoffs and battery straps | Ours used printed arms. Keep spares. Screw length matters near motor windings. |

This is a record of the hardware I used. Check thrust, current, cooling and weight for your combination. A 30 A sticker does not establish the safe current of a motor, wire, board or battery.

### Tools worth having before you start

- A multimeter with DC volts and continuity, insulated probes and clip leads.
- Soldering iron, solder, heat shrink, insulated connectors, wire suitable for the expected current and a way to secure it.
- A screwdriver set, eye protection, labels and a ruler.
- A suitable current limiter for the first power check, often called a **smoke stopper**. It helps limit fault current. It is for the initial check only.
- A USB **data** cable, a Linux laptop for the optional live tools and a compatible charger for the LiPo.

## Does the frame fit?

I originally thought of this as a five-inch project. The 1045 propellers I ended up with have a **10-inch** diameter. That changed the space I needed.

1. Make two paper circles, each **254 mm** across. Punch a tiny hole at each center.
2. With power disconnected, place the paper centers over two neighboring shafts. Repeat for all four neighboring pairs.
3. Leave extra room for flex. If adjacent centers are 254 mm apart, the tips would just touch. Check clearance from the body, battery and wires throughout each circle.
4. Check that the arms do not twist, all four shafts point up and the motor screws cannot reach copper windings. Replace cracked parts before testing.

![Quad X motor map with front in red, the four ESCs on their arms and suggested positions of the electronics](../images/diagrams/Quad-X-layout.png)

The middle of this diagram is one practical arrangement. My wiring changed several times. The four corner numbers and the motion sensor orientation are what I preserve through a rebuild. The green marker represents a tape arrow you make.

## A quick vocabulary check

**Roll** is tipping left or right. **Pitch** is tipping the nose up or down. **Yaw** is turning flat on the table. **Throttle** asks the motors for more or less overall output. **Arming** enables the motor outputs. With my settings the motors can spin as soon as I arm, even with the throttle stick down.

**LiPo handling** — follow the pack and charger instructions. Use the correct chemistry and cell count on a compatible balance charger, on a nonflammable surface away from combustibles. Stay with it while charging. Never charge a swollen, damaged or hot pack. See the [battery safety reference](../reference/sources.md).

**Ready for chapter 2** when you can point to all four corners, identify the two power paths and fit the paper circles with room to spare.

[Next — connect the boards and check power](02-wiring.md)
