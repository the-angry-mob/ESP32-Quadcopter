[Home](../README.md) · [Repair index](troubleshooting.md) · [Recorded data](../bench/README.md)

# The build log

I started by trying to make a little 3D model move. By the end I was reading motor commands over a serial port and trying to explain to myself why the **right** two numbers should go up when I lifted the **left** side. Here are the bits in between that I would have liked to see in somebody else's build log.

## Where it began: the printable frame (November 19)

Before I had the flight electronics working, I started a conversation with Claude to explore a 5-inch printed FPV frame. I wanted something that looked good and was straightforward to print. I then realized I had larger propellers and wanted to use the motors I already owned. The discussion moved to a larger design, with a separate ESP32 flight controller and a possible ESP32-CAM for video. Those early CAD and camera ideas were proposals, not claims about the final flying configuration. I struggled with the Blender imports and with understanding what every part was for. I sent printable parts to my university and started learning electronics while waiting for the prints.

| Early receiver | Blue printed arm, ESC | Blue printed arm, motor |
| --- | --- | --- |
| ![Receiver from my original Claude conversation](../images/build/claude-early-receiver.png) | ![Early blue printed arm and taped speed controller](../images/build/claude-blue-arm-esc.png) | ![Early gold motor on blue printed arm](../images/build/claude-blue-arm-motor.png) |

These are photos from the early project, not proof that the proposed frame or camera system was used on the final aircraft. The final image on the README shows a later black frame. I am not including the abandoned CAD concepts as ready-to-print files, because I did not verify that they match the final build.

## Days 1 and 2: learning the basics with Claude

My original goal was to understand each component instead of simply copying instructions. I asked what a breadboard, GPIO, power distribution board and throttle stick actually were. I was worried about the difference between USB power and the board's internal voltage. The first hurdle was an MPU6050 that lit up but was not detected, even after trying replacement hardware. I also encountered a serial-port error, a model that sometimes froze, and fast yaw drift while the sensor was stationary. The original chat documents these as separate symptoms, not a single proven fault.

I reported completing the sensor milestone and then the receiver milestone. The handoff to ChatGPT was at Day 3, when I wanted to start dealing with the motors and ESCs. The original Claude conversation and my 15-page saved excerpt are the source for this early chapter. The following entries describe the later assembly and repair work with ChatGPT.

## The breadboard came out first

I had the ESP32 connected and the sensor was supposed to be there. I removed the breadboard and tried female-to-female jumpers directly. I finally saw the model respond. I had also been changing bus speed, so it was a terrible experiment for finding a single cause. It was a great reason to simplify my test circuit.

| First circuit | Later installation |
| --- | --- |
| ![A loose ESP32, blue sensor and FlySky receiver on a table](../images/build/first-circuit.jpg) | ![An early installation with the wiring exposed in the center of the quad](../images/build/inside.jpg) |

The right photo is an intermediate wiring stage. Those loose jumpers and exposed connections are useful for diagnosis. They need insulation, retention and strain relief before flight.

## The LED that fooled me

A tiny component on the MPU board broke. The model still responded for a while, which made it tempting to keep using it. Later a sensor became extremely hot, and I had to replace a melted wire. That is where I should have stopped immediately.

A replacement lit up. I measured **3.36 V** at the module. The firmware still said `NO_GYRO`. Another module eventually appeared as `MPU6050/I2C`. I cannot identify the failed component from this photo or establish the exact electrical cause.

| Earlier mounting | The damaged area |
| --- | --- |
| ![A blue MPU module mounted across the frame with four jumper sockets](../images/build/imu.jpg) | ![Close view of the damaged area beside the small surface-mount components](../images/build/imu-damage.jpg) |

Now I ask three questions in order. Is it getting the right voltage? Can the ESP32 talk to it? Does the motion it reports make sense?

## The day I had a very convincing simulator

In the Receiver tab the sticks moved. In the Motors tab the sliders moved. On the table, silence.

The slider value was a request. The yellow plug carried the energy. And the radio still had to get past the arming checks. I had been testing three different things and treating them like one problem.

The browser serial picker showed no ports, so I switched to a Linux Python check. With no flight pack, I moved SwA once. AUX 1 went from 1000 to 2000. The controller reported armed. The outputs went from four 1000s to **1072, 1070, 1070, 1070**, then went back down when I disarmed. For the first time I could see exactly where the command was going.

[Read the three samples](../bench/records/usb-switch.csv)

## My best cable-management idea broke the motors

I flipped the ESP32 to change how it sat in the frame. After reconnecting it I still had the gyro and the receiver, but the motors had stopped working. One connector was on the wrong pin.

That is why the [pin drawing](../images/diagrams/esp32-pins.png) shows where the USB port is. I also keep a picture of both header rows and mark each lead before pulling it off.

## The motor I missed

All four cans looked almost the same. M4 said **A2212/15T 930 KV**. I changed the motors to match and recorded first movement again. The gap between the first and last motor went from **42 to 40 microseconds**. The matching motors did not make the difference disappear.

At another point the motor mount on arm 2 broke. I printed a replacement. The photo is a good reminder that a motor attached by three wires can still get electricity long after it has stopped being attached to the frame.

| Different winding on M4 | The end of arm 2 |
| --- | --- |
| ![930 KV label on the odd motor](../images/build/odd-motor.jpg) | <img src="../images/build/broken-arm.jpg" alt="A separated motor mount on the workbench" width="220"> |

## One more silent receiver

My first tilt check refused to start. Roll and pitch were almost perfect, and all four commands were 1000. The odd readings were **AUX 1 at 1500** and **flags 0x6**. The radio in my hands was on. The receiver on the frame was dark.

I had disconnected the wire that supplied it. Restoring the receiver supply made the test work. That shared power path is specific to this build. [Check how your receiver is powered](02-wiring.md#which-cable-do-i-plug-in) before trying the USB tools.

## First steady hover

The final four-direction test showed the lower pair getting the larger command every time. I also checked which physical motor was on each corner and which way it spun. With the matching motors and repaired frame, the quad flew and held a steady hover.

I don't have measured flight time or a thrust curve to share. I do have the readings that helped me get to that first hover. [You can replay them](../bench/README.md) without owning a single component.
