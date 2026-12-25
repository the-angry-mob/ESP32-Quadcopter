[Home](../README.md) · [Recorded CLI excerpts](../bench/records/firmware.txt) · [Sources](sources.md)

# What I actually recorded

Use these numbers to compare a build. There is no complete final dump to restore. A new frame, sensor mount, radio or set of speed controllers can require different settings.

## Hardware and firmware

| Item | Recorded value | Evidence or qualification |
| --- | --- | --- |
| Firmware | ESPF ESP32 v0.2.1, `120a1a6`, API 1.43 | CLI header, Feb 4 2025 build |
| Computer | Ubuntu, Configurator 10.10.0 | Desktop screenshots |
| Sensor | MPU6050/I2C, SCL 22, SDA 21, 400 kHz | `status`, `get i2c` |
| Radio input | PPM/CH1 → GPIO35, AETR1234 | Original wiring notes and [classic target](https://github.com/rtlopez/esp-fc/blob/120a1a6edee4d197c7aaca386cef4ee2190be1b3/lib/Espfc/src/Target/TargetESP32.h). Verify `get pin_input_rx`. |
| Radio mapping | SwA → CH5 → AUX 1, SwB → CH6 → AUX 2 | Observed channel movements |
| ARM and ANGLE | Both AUX 1, 1700–2100 | [Modes screenshot](../images/setup/modes.png) and later observed ANGLE response |
| Receiver low / center / high | Approximately 1000 / 1500 / 2000, low threshold 1050 | [Receiver screenshot](../images/setup/receiver.png) and switch check |
| Output assignments | M1 D27, M2 D25, M3 D4, M4 D12 | Classic target order matches the pins used. Reconfirm `get pin_output` after moving wires. |
| Output type | PWM 50 Hz, asynchronous 1, four active outputs, Quad X, reversal off | CLI plus Motors tab |
| Output range | Disarmed 1000, idle 1080, maximum 2000 µs | MOTOR_STOP off. Earlier idle was 1070. |
| Voltage checks | PDB regulator 4.92 V, sensor supply 3.36 V | Individual multimeter observations. They do not characterize voltage under load. |

## The timing changed during the project

| Stage | What was observed |
| --- | --- |
| Early bottleneck | Requested 2 kHz, measured gyro read task about 903 Hz |
| After changing I²C speed | Measured gyro read task 2000 Hz in that run |
| Last working status excerpt | Gyro clock 8000 Hz, gyro rate 2000 Hz, control loop and mixer 1000 Hz, accelerometer 500 Hz |
| Independent ESC setting | Conventional PWM at 50 Hz |

The last status report establishes the effective rates. The earlier `pid_sync 1` belongs to an earlier session. Likewise, `gyro_align CW180` came from an old mount. Neither is a reliable final setting for a rebuild. There is no verified final PID tune, sensor pin-edge orientation, ESC model-specific calibration record or universal failsafe percentage.

## Read your board

Props off, USB only, motor power disconnected. These are inspection commands. Enter one at a time.

```text
version
status
stats
get pin
get pin_input_rx
get pin_output
get i2c
get gyro_align
get pid_sync
get output_motor
get output_min
get output_max
get mode
get features
```

`get` may print lines starting with `set`. They are the returned values. Don't paste them back blindly. Keep backups private, especially a `dump` that may include Wi-Fi settings.

[Compare with the original measurements](../bench/README.md)
