[Home](../README.md) · [Settings](settings.md)

# Sources and credits

The account of the build, component photographs, screenshots and transcribed measurements come from this project. The diagrams are explanatory drawings. The board in the middle of the frame is a suggested layout, and the pin map shows the classic 30-pin ESP32 used here.

## Software I built on

- **[ESP-FC by rtlopez and contributors](https://github.com/rtlopez/esp-fc)** runs on the ESP32. My CLI identified [commit 120a1a6](https://github.com/rtlopez/esp-fc/commit/120a1a6edee4d197c7aaca386cef4ee2190be1b3). See its [flashing guide](https://github.com/rtlopez/esp-fc/blob/120a1a6edee4d197c7aaca386cef4ee2190be1b3/README.md#flashing), [setup instructions](https://github.com/rtlopez/esp-fc/blob/120a1a6edee4d197c7aaca386cef4ee2190be1b3/docs/setup.md) and [CLI guide](https://github.com/rtlopez/esp-fc/blob/120a1a6edee4d197c7aaca386cef4ee2190be1b3/docs/cli.md).
- **[Betaflight Configurator 10.10.0](https://github.com/betaflight/betaflight-configurator/releases/tag/10.10.0)** provided the desktop interface in the screenshots. Some features in that interface are not implemented by ESP-FC.
- **[Espressif's web flashing tool](https://espressif.github.io/esptool-js/)** is the browser tool named in the original ESP-FC release instructions.

### How I checked the numbers

| Question | Source at the exact firmware revision |
| --- | --- |
| Which pins are the defaults? | [TargetESP32.h](https://github.com/rtlopez/esp-fc/blob/120a1a6edee4d197c7aaca386cef4ee2190be1b3/lib/Espfc/src/Target/TargetESP32.h) |
| How are rear right, front right, rear left and front left mixed? | [Output/Mixers.h](https://github.com/rtlopez/esp-fc/blob/120a1a6edee4d197c7aaca386cef4ee2190be1b3/lib/Espfc/src/Output/Mixers.h) |
| What do the command names mean? | [Cli.h](https://github.com/rtlopez/esp-fc/blob/120a1a6edee4d197c7aaca386cef4ee2190be1b3/lib/Espfc/src/Cli.h) |
| What do arming flags and mode bits mean? | [ModelConfig.h](https://github.com/rtlopez/esp-fc/blob/120a1a6edee4d197c7aaca386cef4ee2190be1b3/lib/Espfc/src/ModelConfig.h) |
| How are the USB responses laid out? | [MspProcessor.h](https://github.com/rtlopez/esp-fc/blob/120a1a6edee4d197c7aaca386cef4ee2190be1b3/lib/Espfc/src/Msp/MspProcessor.h) |
| Where is ANGLE handled? | [Controller.cpp](https://github.com/rtlopez/esp-fc/blob/120a1a6edee4d197c7aaca386cef4ee2190be1b3/lib/Espfc/src/Controller.cpp) |

## Hardware and safe handling

- [Espressif board power options](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html), [GPIO input tolerance](https://docs.espressif.com/projects/esp-faq/en/latest/hardware-related/hardware-design.html) and [GPIO12 boot behavior](https://docs.espressif.com/projects/esptool/en/latest/esp32/advanced-topics/boot-mode-selection.html). These explain the electrical precautions. Use the schematic for your particular development board before choosing a supply path.
- FlySky [FS-i6X transmitter manual](https://www.flyingtech.co.uk/wp-content/uploads/2021/03/FS-i6XUsermanual20160817.pdf), especially auxiliary channels, auxiliary switches, failsafe and output mode. [FS-iA6B receiver manual](https://originhobbies.com/wp-content/uploads/2025/11/FS-iA6B-User-manual-20240327.pdf) covers port functions, binding and antenna clearance.
- [Fluke on continuity testing](https://www.fluke.com/en-gb/learn/blog/digital-multimeters/how-to-test-for-continuity) and [Spektrum LiPo handling and charging precautions](https://my.spektrumrc.com/ProdInfo/Files/SMART%20Batteries%20Safety%20Sheet%20Update%20Manual-MULTI.pdf). Always follow the pack and charger manufacturer's limits.
- ArduPilot's illustrations of [propeller edges and brushless motor rotation](https://ardupilot.org/copter/docs/connect-escs-and-motors.html), [power-source isolation](https://docs.ardupilot.org/copter/docs/common-powering-the-pixhawk.html) and [ESC calibration differences](https://ardupilot.org/copter/docs/esc-calibration.html) explain general principles. Use ESP-FC's own output order and setup for this project. Other flight controllers can number their motors differently.

## Project scope

This repository shares a personal build and the associated diagnostic tools. The firmware and configurator are linked upstream and retain their own terms. No firmware binaries, chat transcripts, Wi-Fi credentials or generic flashable settings file are included. Claude helped with the initial chassis exploration and the first two learning milestones, and ChatGPT helped with the later assembly, troubleshooting and documentation. I checked the original shared conversation and my saved 15-page excerpt for the early timeline. Three additional photographs from that excerpt are included, but the transcript itself and private conversation links are not published. AI tools helped organize my build notes, draw the diagrams and develop the Python checks. The live helpers were adapted for this repository and tested with simulated replies. Physical measurements are identified separately.
