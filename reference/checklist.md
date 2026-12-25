[Home](../README.md) · [Detailed checks](../docs/06-hover.md)

# Bench and field checklist

**Build / revision** __________________   **Date** __________   **Checked with** __________________

## All power removed

- [ ] USB and battery unplugged. Propellers and loose adapters off.
- [ ] No cracked arms, loose mounts, pinched insulation, exposed joints or damaged battery.
- [ ] Motor screws clear of windings. Wire paths, board insulation and polarity checked.
- [ ] Correct regulator identified. No direct battery feed to VIN. No parallel 5 V sources.
- [ ] MPU6050 secure. Forward direction marked. M4/M2 at the front.

## Isolated logic checks

- [ ] Regulated output verified before attaching electronics. Standalone 5 V reading ______ V.
- [ ] USB-only supply path verified. Flight pack away. Motor circuits unpowered.
- [ ] Sensor detected, level calibrated, all axes correct and I²C counter steady.
- [ ] Correct transmitter model, stick directions and endpoints. SwA OFF means disarmed.
- [ ] Verified ANGLE and lower-side corrections. Link-loss behavior and safe reconnection confirmed.

## Bare motor tests only

- [ ] No blades, nuts or loose adapters. Secured, intact frame. Clear area and eye protection.
- [ ] ESC protocol, voltage and endpoint requirements confirmed against the actual hardware.
- [ ] M1 rear right clockwise. M2 front right counterclockwise.
- [ ] M3 rear left counterclockwise. M4 front left clockwise.
- [ ] All four restart smoothly. No excessive vibration or heat. Test mode off.
- [ ] With USB removed and verified standalone power, arming and disarming work. Battery disconnected again.

## Authorized flight area

- [ ] Site, permission, weather, separation from people and emergency plan checked with an experienced pilot.
- [ ] Radio range and failsafe checks completed in accordance with the radio manual.
- [ ] Battery healthy and charged. A conservative battery monitoring and landing plan is in place.
- [ ] All power removed before mounting propellers. Correct direction, face, fasteners and blade clearance.
- [ ] Battery secured, balance checked, no loose cables. Radio on, correct model, SwA off, throttle low.
- [ ] Clear launch and landing area. After landing, disarm, wait for a complete stop and disconnect the battery.

**Stop for an uncertain item.** Repeat the affected checks after a repair or hard landing. A checked box cannot establish airworthiness.
