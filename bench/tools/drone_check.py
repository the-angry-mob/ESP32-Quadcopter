#!/usr/bin/env python3
"""Disarmed attitude check. No props, no flight pack. Keep the radio off."""
from collections import deque
from statistics import median
import sys
import time

from msp import Stop, check_profile, live, read_values


class Monitor:
    def __init__(self, fd, low):
        self.fd = fd
        self.low = low
        self.errors = None

    def sample(self):
        _, errors, sensors, modes = read_values(self.fd, 101, '<HHHI')
        if modes & 1:
            raise Stop('Board reports ARMED. Keep clear and leave the battery disconnected.')
        if sensors & 33 != 33:
            raise Stop('Accelerometer or gyro missing. Check the MPU wiring with power off.')
        if self.errors is None:
            self.errors = errors
        if errors != self.errors:
            raise Stop(f'I2C errors changed from {self.errors} to {errors}. Check sensor wiring.')
        outputs = read_values(self.fd, 104, '<4H')
        if outputs != (self.low,)*4:
            raise Stop(f'Unexpected motor commands {outputs}. Leave the battery out.')
        r, p, h = read_values(self.fd, 108, '<hhh')
        if abs(r)>1801 or abs(p)>1801 or abs(h)>360:
            raise Stop('Implausible angle data. Check the firmware and sensor.')
        return r/10, p/10, h


def delta(a, b):
    return (a-b+180) % 360 - 180


def offset(v, base):
    return tuple(delta(x, y) for x, y in zip(v, base))


def angles(v):
    return f'roll {v[0]:+5.1f}   pitch {v[1]:+5.1f}   turn {v[2]:+4.0f} deg'


def capture(mon, message, base=None, step='level', seconds=32):
    # Tolerances below are sampling guides, not a test of airworthiness.
    print('\n'+message, flush=True)
    start = time.monotonic()
    last_display = 0
    samples = deque(maxlen=9)
    longest = (0, 0, 0)
    while time.monotonic() - start < seconds:
        v = mon.sample()
        if base is not None:
            v = offset(v, base)
        now = time.monotonic()
        if max(map(abs, v)) > max(map(abs, longest)):
            longest = v
        if sys.stdout.isatty() and now-last_display > .22:
            print('   '+angles(v), end='     \r', flush=True)
            last_display = now
        tilt = max(abs(v[0]), abs(v[1]))
        if step == 'level':
            ready = now-start >= 2.0
        elif step == 'flat':
            ready = tilt <= 4
        elif step == 'turn':
            ready = 20 <= abs(v[2]) <= 80 and tilt <= 6
        else:
            ready = 12 <= tilt <= 40
        if ready:
            samples.append(v)
        else:
            samples.clear()
        if len(samples) == samples.maxlen:
            mid = tuple(median(c) for c in zip(*samples))
            if all(max(abs(delta(x,y)) for x,y in zip(row,mid)) < 3.5 for row in samples):
                print('   Recorded  '+angles(mid)+'       ', flush=True)
                return mid
        time.sleep(.075)
    raise Stop('No stable reading for '+step+'. Largest movement: '+angles(longest))


def diagnose(records):
    level, left, rear, turn = records
    notes = []
    if max(map(abs, level[:2])) > 4:
        notes.append('Level reading offset. Check that the frame and MPU sit flat.')
    # ESP-FC Quad X: positive roll = right side down, positive pitch = nose down.
    # Left side up and rear up are the same respective motions.
    for label, row, axis in [('Left edge up',left,0), ('Rear edge up',rear,1)]:
        main, cross = row[axis], row[1-axis]
        if abs(cross) > abs(main):
            notes.append(label+' mainly changed the other axis. Check sensor orientation.')
        elif main < 0:
            notes.append(label+' read backwards. Check the movement and sensor orientation.')
        elif main < 11 or abs(cross)>0.5*main:
            notes.append(label+' gave a mixed tilt. Repeat lifting both corners evenly.')
    if turn[2] < 0:
        notes.append('Clockwise turn read backwards. Recheck the turn from above.')
    return notes

def bench(fd):
    low, idle, top = check_profile(fd, exact_idle=False)
    mon = Monitor(fd, low)
    print('\nUSB ONLY. Stand behind the drone, facing its front. Do not strain the cable.')
    print('Front pair M4 + M2 points away. Rear pair M3 + M1 is near you.')
    print('Hold each position for a second. Readings advance automatically.')
    level = capture(mon, '1/6   Keep the drone flat on the table.', seconds=12)
    if max(map(abs,level[:2])) > 12:
        raise Stop('Large tilt while flat. Check how the MPU is mounted before continuing.')
    left = capture(mon, '2/6   Raise the LEFT edge (M3 + M4) about 20 degrees. Hold.', level, 'left')
    capture(mon, '3/6   Set it flat again.', level, 'flat')
    rear = capture(mon, '4/6   Raise the REAR edge (M3 + M1) about 20 degrees. Hold.', level, 'rear')
    flat = capture(mon, '5/6   Set it flat again. Wait for the next instruction.', level, 'flat')
    origin = tuple(x+y for x,y in zip(level,flat))
    turn = capture(mon, '6/6   Keep it flat. Turn its nose right about 40 degrees, clockwise from above.', origin, 'turn')
    readings = level, left, rear, turn
    notes = diagnose(readings)
    print('\n---- ATTITUDE SUMMARY ----')
    print(f'Quad X / PWM 50 Hz / commands {low}, {idle}, {top} us')
    print('Disarmed outputs 4 x 1000. I2C count unchanged at', mon.errors)
    for label, reading in zip(('Flat','Left up','Rear up','Turn right'), readings):
        print(f'{label:11} '+angles(reading))
    for note in notes:
        print('CHECK:', note)
    if not notes:
        print('The three movement directions match the prompts.')
    print('ESC calibration and motor speeds remain unverified. Do not fly based on this check.')
    return 2 if notes else 0


if __name__ == '__main__':
    sys.exit(live("Attitude check", bench, radio=False))
