#!/usr/bin/env python3
"""Compare ANGLE corrections in four directions. No LiPo, no props, no throttle."""
from collections import deque
from statistics import median
import sys
import time

from msp import Stop, check_profile, describe, live, sample


def check_controls(f):
    if not 950 <= f.rc[3] < 1050:
        raise Stop('Throttle must stay fully down. ' + describe(f))
    if any(abs(x - 1500) > 40 for x in f.rc[:3]):
        raise Stop('Leave the steering sticks centered and throttle fully down. ' + describe(f))
    if max(abs(f.roll), abs(f.pitch)) > 32:
        raise Stop('Too much tilt. Use small movements. ' + describe(f))


def wait_off(fd, seconds, after=False, errors=None):
    end = time.monotonic() + seconds
    stable = 0
    while True:
        f = sample(fd)
        if errors is None:
            errors = f.errors
        if errors != f.errors:
            raise Stop('I2C errors changed. ' + describe(f))
        if after and f.rc[3] >= 1050:
            raise Stop('Throttle high. ' + describe(f))
        if not after and (f.armed or f.rc[4] > 1500 or f.rc[3] >= 1050):
            raise Stop('Start with SwA OFF and throttle DOWN. ' + describe(f))
        ok = (not f.armed and not f.flags and not (f.modes & 16)
              and 950 <= f.rc[4] <= 1100 and 950 <= f.rc[3] < 1050
              and f.motors == (1000,)*4 and max(abs(f.roll), abs(f.pitch)) <= 4
              and all(abs(x-1500) <= 40 for x in f.rc[:3]))
        stable = stable+1 if ok else 0
        if stable >= 8:
            return f
        if time.monotonic() >= end:
            raise Stop('Could not confirm flat and disarmed with SwA off. ' + describe(f))
        time.sleep(.08)


def observe_arm(fd, errors):
    print('\nUSB ONLY. Check the yellow battery plug is physically disconnected again.')
    print('Keep the left stick fully down. The motors must stay still and silent.')
    print('When ready, flip SwA ON once. Leave the drone level for now.', flush=True)
    end = time.monotonic() + 25
    while time.monotonic() < end:
        f = sample(fd)
        check_controls(f)
        if f.errors != errors or f.flags or f.modes & 16:
            raise Stop('Arming blocked or sensor error. ' + describe(f))
        if f.armed:
            if not 1700 <= f.rc[4] <= 2050:
                raise Stop('Armed without SwA high. ' + describe(f))
            return
        time.sleep(.06)
    raise Stop('No arming detected. Do not change safety settings. ' + describe(f))


def active(fd, errors):
    f = sample(fd)
    check_controls(f)
    if f.errors != errors:
        raise Stop(f'I2C count changed from {errors} to {f.errors}.')
    if not f.armed or not 1700 <= f.rc[4] <= 2050:
        raise Stop('SwA went low or the board disarmed. ' + describe(f))
    if not f.angle:
        raise Stop('ANGLE is inactive. Check the Modes tab later with SwA OFF.')
    if f.flags or f.modes & 16 or any(not 1080 <= x <= 2000 for x in f.motors):
        raise Stop('Unexpected status or motor readings. ' + describe(f))
    return f


# 'Up' designates the edge the user raises. The motors on the opposite, lower
# edge should get a larger command in ANGLE mode after angular motion settles.
# Indices are zero-based M1 rear right, M2 front right, M3 rear left, M4 front left.
TILTS = (
    ('LEFT',  'M3 + M4', 0,  1, (0, 1)),
    ('RIGHT', 'M1 + M2', 0, -1, (2, 3)),
    ('REAR',  'M3 + M1', 1,  1, (1, 3)),
    ('FRONT', 'M4 + M2', 1, -1, (0, 2)),
)


def capture(fd, errors, label, axis=None, sign=0):
    print(label, flush=True)
    start = time.monotonic()
    history = deque(maxlen=13)
    last = start
    while time.monotonic() - start < 18:
        f = active(fd, errors)
        a = (f.roll, f.pitch)
        if axis is None:
            ready = max(map(abs, a)) < 3.5
        else:
            ready = 9 <= sign*a[axis] <= 23 and abs(a[1-axis]) <= 4.5
        if ready:
            history.append(f)
        else:
            history.clear()
        if time.monotonic()-last > 0.35 and sys.stdout.isatty():
            print(f'    Roll {f.roll:+5.1f}°    Pitch {f.pitch:+5.1f}°   Hold still ...   ',end='\r',flush=True)
            last = time.monotonic()
        if len(history) == history.maxlen:
            if all(max(v)-min(v) < 2.7 for v in zip(*[row[:2] for row in history])):
                print('    Recorded.                                            ', flush=True)
                return list(history)[3:]
        time.sleep(.065)
    raise Stop('No steady reading for this movement. ' + describe(f))


def evaluate(rows, low):
    other = tuple(i for i in range(4) if i not in low)
    diffs = [(sum(f.motors[i] for i in low)-sum(f.motors[i] for i in other))/2
             for f in rows]
    motors = tuple(median(x) for x in zip(*(f.motors for f in rows)))
    # Conservative reporting filter only. This is not a flight tuning threshold.
    if median(diffs) < -3 and sum(d < 0 for d in diffs) >= 8:
        result = 'OPPOSITE'
    elif (median(diffs) >= 3 and sum(d > 0 for d in diffs) >= 8
          and min(motors[i] for i in low) > max(motors[i] for i in other)):
        result = 'expected'
    else:
        result = 'unclear'
    return result, median(diffs), motors

def run(fd):
    check_profile(fd)
    print('Checking for steady USB readings with SwA OFF ...', flush=True)
    start = wait_off(fd, 12)
    print('Disarmed. No motor power allowed. Grip the center frame only. Keep the cable slack.')
    print('Stand behind M3 and M1. M4 and M2 point away from you. Keep the sticks still.')
    print('For each prompt raise ONE edge about 15 degrees, then hold for one second.')
    print('If confused or interrupted, switch SwA OFF immediately. Never connect the battery.')
    observe_arm(fd, start.errors)
    time.sleep(.25)
    flat = capture(fd, start.errors, 'ANGLE check. Hold flat.')
    report = []
    for n,(side, pair, axis, sign, low) in enumerate(TILTS, 1):
        rows = capture(fd, start.errors, f'{n}/4   Raise the {side} edge ({pair}) slightly. Hold.', axis, sign)
        result, diff, motors = evaluate(rows, low)
        record = (f'{side:5} up   {median(x.roll for x in rows):+5.1f}  '
                  f'{median(x.pitch for x in rows):+5.1f}    '
                  + ' '.join(f'{x:4.0f}' for x in motors)
                  + f'   {diff:+5.1f} us   {result}')
        report.append(record)
        if result == 'OPPOSITE':
            break
        if n < len(TILTS):
            capture(fd, start.errors, 'Set it flat again and hold.')
    print('\nSwitch SwA OFF NOW. Set the drone flat. Leave the battery unplugged.',flush=True)
    done = wait_off(fd, 18, after=True, errors=start.errors)
    print('\n---- ANGLE SUMMARY ----')
    print('ANGLE observed. Four commands returned to 1000 with SwA OFF.')
    print('I2C count unchanged at', done.errors)
    print('Raised     Roll  Pitch      M1   M2   M3   M4   Low - high')
    print('Flat      %5.1f  %5.1f    ' % (median(x.roll for x in flat),median(x.pitch for x in flat))
          + ' '.join(f'{median(c):4.0f}' for c in zip(*(x.motors for x in flat))))
    for line in report:
        print(line)
    ok = len(report) == 4 and all(s.endswith('expected') for s in report)
    if ok:
        print('The lower pair received higher commands in all four poses.')
    else:
        print('Check needed. Do not raise throttle to force a result.')
    print('Command readings only. ESC calibration, actual thrust and flight stability are unverified.')
    return 0 if ok else 2


if __name__ == '__main__':
    sys.exit(live("Tilt check", run))
