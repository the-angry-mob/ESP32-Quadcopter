[Home](README.md)

# Where everything lives

If you're building the quad, follow the numbered guides. If you just want to see the data, start with [bench/README.md](bench/README.md). To publish a copy, keep this folder structure so the image links work.

## At the top

| File | Purpose |
| --- | --- |
| [README.md](README.md) | Illustrated step-by-step build tutorial and navigation |
| FILES.md | This index |
| [.gitignore](.gitignore) | Excludes local caches, private notes, environment files and ordinary logs |

## docs/ — the tutorial

| File | Purpose |
| --- | --- |
| [README.md](docs/README.md) | Choose a chapter by the question you have |
| [01-parts.md](docs/01-parts.md) | Parts, tools, printed arms and propeller clearance |
| [02-wiring.md](docs/02-wiring.md) | ESP32 headers, sensor, receiver, PDB, power and grounds |
| [03-firmware.md](docs/03-firmware.md) | Installing ESP-FC, Ubuntu USB troubleshooting and alignment |
| [04-radio.md](docs/04-radio.md) | PPM, channels, SwA, SwB and signal loss |
| [05-motors.md](docs/05-motors.md) | PWM, first movement, idle, ESC endpoints and spin direction |
| [06-hover.md](docs/06-hover.md) | Correction check, propeller matching and flight preparation |
| [07-rebuild.md](docs/07-rebuild.md) | How to transfer the electronics to a new chassis |
| [journey.md](docs/journey.md) | The story of the repairs and the first steady hover |
| [troubleshooting.md](docs/troubleshooting.md) | Faults indexed by symptom and arming flags |

## firmware/ — ESP-FC release

- [README.md](firmware/README.md) — firmware version and origin.
- [espfc_v0.2.1_esp32_0x00.bin.zip](firmware/espfc_v0.2.1_esp32_0x00.bin.zip) — supplied archive.
- [SHA256SUMS](firmware/SHA256SUMS) — archive integrity checksum.
- [LICENSE-ESP-FC.txt](firmware/LICENSE-ESP-FC.txt) — upstream license.

## bench/ — scripts and measurements

| File | Purpose |
| --- | --- |
| [README.md](bench/README.md) | Procedure, assumptions, examples and limits |
| [tools/replay.py](bench/tools/replay.py) | Offline analysis of the recorded CSV files |
| [tools/msp.py](bench/tools/msp.py) | Shared Linux serial reader and read-only message allowlist |
| [tools/drone_check.py](bench/tools/drone_check.py) | Disarmed motion check |
| [tools/swa_check.py](bench/tools/swa_check.py) | Observe one manual arm and disarm cycle on an isolated bench |
| [tools/tilt_check.py](bench/tools/tilt_check.py) | Compare four pairs of ANGLE commands with no motor power |
| [tests/test_bench.py](bench/tests/test_bench.py) | Simulated firmware and offline tests |
| [records/firmware.txt](bench/records/firmware.txt) | Selected CLI and USB readings |
| [records/usb-switch.csv](bench/records/usb-switch.csv) | Radio and motor commands before, during and after SwA |
| [records/starts.csv](bench/records/starts.csv) | Manual propeller-free first-motion readings |
| [records/tilt.csv](bench/records/tilt.csv) | Four directional tests plus level reference |

## reference/ — at the workbench

| File | Purpose |
| --- | --- |
| [README.md](reference/README.md) | Quick reference index |
| [settings.md](reference/settings.md) | Observed configuration, differences between stages and CLI checks |
| [checklist.md](reference/checklist.md) | Bench and field checks |
| [Quad-X-mounting-guide.pdf](reference/Quad-X-mounting-guide.pdf) | Two printable assembly drawings |
| [sources.md](reference/sources.md) | Pinned firmware references, manuals and attribution |

## images/ — photo and diagram index

[README.md](images/README.md) opens the visual index. Select any filename below to see the original view at full size.

| Folder | Files |
| --- | --- |
| build/ — overview | [quad.jpg](images/build/quad.jpg), [open-frame.jpg](images/build/open-frame.jpg), [inside.jpg](images/build/inside.jpg) |
| build/ — electronics | [esp32.jpg](images/build/esp32.jpg), [first-circuit.jpg](images/build/first-circuit.jpg), [flysky.jpg](images/build/flysky.jpg), [imu.jpg](images/build/imu.jpg) |
| build/ — power and ESCs | [battery.jpg](images/build/battery.jpg), [power-board.jpg](images/build/power-board.jpg), [esc.jpg](images/build/esc.jpg), [signal-ground.jpg](images/build/signal-ground.jpg) |
| build/ — repairs | [imu-damage.jpg](images/build/imu-damage.jpg), [odd-motor.jpg](images/build/odd-motor.jpg), [broken-arm.jpg](images/build/broken-arm.jpg) |
| setup/ | [receiver.png](images/setup/receiver.png), [modes.png](images/setup/modes.png), [failsafe.jpg](images/setup/failsafe.jpg), [motors.png](images/setup/motors.png), [idle.jpg](images/setup/idle.jpg) |
| diagrams/ | [esp32-pins.png](images/diagrams/esp32-pins.png), [power.png](images/diagrams/power.png), [Quad-X-layout.png](images/diagrams/Quad-X-layout.png), [tilt-results.png](images/diagrams/tilt-results.png), [wiring.svg](images/diagrams/wiring.svg), [flashing.svg](images/diagrams/flashing.svg) |
| build/ — early design stage | [early-receiver.png](images/build/early-receiver.png), [early-blue-arm-esc.png](images/build/early-blue-arm-esc.png), [early-blue-arm-motor.png](images/build/early-blue-arm-motor.png) |
