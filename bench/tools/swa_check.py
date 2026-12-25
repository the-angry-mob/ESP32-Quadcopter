#!/usr/bin/env python3
"""Watch one manual SwA cycle over USB. Never use with props or motor power."""
import sys
import time

from msp import Stop, check_profile, describe, live, sample


def checked(fd, errors):
    f = sample(fd)
    if errors is not None and f.errors != errors:
        raise Stop("I2C count changed. " + describe(f))
    if not 950 <= f.rc[3] < 1050 or any(abs(x - 1500) > 40 for x in f.rc[:3]):
        raise Stop("Throttle must stay down and steering centered. " + describe(f))
    if max(abs(f.roll), abs(f.pitch)) > 5:
        raise Stop("Keep the frame flat. " + describe(f))
    return f


def off(f):
    return (not f.armed and 950 <= f.rc[4] <= 1100 and f.motors == (1000,) * 4
            and not f.flags and not f.modes & 16)


def bench(fd):
    _, idle, _ = check_profile(fd, exact_idle=False)
    errors = None
    consecutive = 0
    deadline = time.monotonic() + 12
    while consecutive < 8:
        f = checked(fd, errors)
        errors = f.errors
        if f.armed or f.rc[4] > 1600:
            raise Stop("Start with SwA OFF. " + describe(f))
        consecutive = consecutive + 1 if off(f) else 0
        if time.monotonic() >= deadline:
            raise Stop("No stable disarmed state. " + describe(f))
        time.sleep(.07)
    print("OFF  ", describe(f))
    print("USB only. Verify no motor power. SwA ON for one second, then OFF.", flush=True)
    deadline = time.monotonic() + 25
    seen = None
    while time.monotonic() < deadline:
        f = checked(fd, errors)
        high = 1700 <= f.rc[4] <= 2050
        if f.flags or f.modes & 16:
            raise Stop("Arming blocked or failsafe active. " + describe(f))
        if high:
            if seen is None:
                print("SwA OFF now.", flush=True)
                deadline = time.monotonic() + 4
            if seen is None or (f.armed and min(f.motors) >= idle):
                seen = f
        elif seen is not None and off(f):
            print("ON   ", describe(seen))
            print("OFF  ", describe(f))
            if not seen.armed or not all(idle <= n <= 2000 for n in seen.motors):
                raise Stop("No complete armed idle reading. Check signal and switch mapping.")
            print("Observed arm and disarm. These are commands, not motor speeds.")
            return 0
        elif f.armed and seen is None:
            raise Stop("Unexpected arming. " + describe(f))
        time.sleep(.06)
    raise Stop("No complete OFF, ON, OFF cycle. Return SwA to OFF.")


if __name__ == "__main__":
    sys.exit(live("SwA check", bench))
