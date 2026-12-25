#!/usr/bin/env python3
"""Read the recorded CSV summaries only. This module never opens a serial port."""
import csv
from pathlib import Path

RECORDS = Path(__file__).resolve().parents[1] / "records"
LOWER = {"left": (1, 2), "right": (3, 4), "rear": (2, 4), "front": (1, 3)}
MOTORS = (1, 2, 3, 4)


def rows(name):
    with (RECORDS / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def commands(row):
    return {i: int(row[f"m{i}_us"]) for i in MOTORS}


def compare(pose, values):
    """Return the lower pair's advantage and whether both outrank the upper pair."""
    lower = [values[i] for i in MOTORS if i in LOWER[pose]]
    upper = [values[i] for i in MOTORS if i not in LOWER[pose]]
    return (sum(lower) - sum(upper)) / 2, min(lower) > max(upper)


def main():
    print("Recorded summaries | offline | commands in microseconds")
    print("\n1. First motion with the propellers removed")
    for row in rows("starts.csv"):
        v = commands(row)
        spread = max(v.values()) - min(v.values())
        margin = int(row["idle_us"]) - max(v.values())
        print(f'{row["run"]:12}  spread {spread} us   idle minus latest start {margin:+d} us')
    print("\n2. Earlier arming check (1070 idle)")
    for row in rows("usb-switch.csv"):
        print(f'{row["state"]:10} AUX1 {row["aux1_us"]}  armed {row["armed"]:3}',
              *commands(row).values())
    print("\n3. Later ANGLE check (1080 idle)")
    print("Raised    M1    M2    M3    M4   Lower pair   Difference")
    seen = []
    for row in rows("tilt.csv"):
        pose, v = row["pose"], commands(row)
        numbers = "  ".join(str(x) for x in v.values())
        if pose == "flat":
            print(f"{pose:6}  {numbers}   reference")
            continue
        gap, separated = compare(pose, v)
        a, b = LOWER[pose]
        print(f"{pose:6}  {numbers}   M{a} + M{b}       {gap:+5.1f} us")
        if not separated or gap != float(row["reported_gap_us"]):
            raise SystemExit("Unexpected record. Compare the CSV with the published table.")
        seen.append(pose)
    if seen != list(LOWER):
        raise SystemExit("Missing, repeated or out-of-order poses.")
    print("All four lower pairs received larger commands. No RPM or thrust was measured.")


if __name__ == "__main__":
    main()
