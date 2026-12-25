"""No hardware. Simulate the wire protocol, prompts and conditional stop paths."""
import contextlib
from functools import reduce
import io
from operator import xor
from pathlib import Path
import struct
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import drone_check
import msp
import replay
import swa_check
import tilt_check


class FakeBoard:
    """MSPv1 responses split into two fragments, with boot noise before the API."""

    def __init__(self, fault=""):
        self.fault = fault
        self.pose = "flat"
        self.high = False
        self.commands = []
        self.chunks = []
        self.actual_print = print
        self.now = 0
        self.fd = -888  # Deliberately invalid on a real machine

    def sleep(self, seconds):
        self.now += seconds

    def prompt(self, *args, **kwargs):
        msg = " ".join(map(str, args))
        if "flip SwA ON once" in msg or "SwA ON for one second" in msg:
            self.high = True
        if "Switch SwA OFF NOW" in msg or msg.startswith("SwA OFF now"):
            self.high = False
            self.pose = "flat"
        if "Set it flat again" in msg:
            self.pose = "flat"
        if "Raise the" in msg:
            self.pose = msg.split("Raise the ")[1].split()[0].lower()
        if "Turn its nose" in msg:
            self.pose = "turn"
        self.actual_print(*args, **kwargs)

    def write(self, fd, request):
        code = request[4]
        if (fd != self.fd or request != b"$M<" + bytes([0, code, code])
                or code not in {1, 4, 36, 42, 90, 101, 104, 105, 108, 131}):
            raise AssertionError("Unexpected outgoing message")
        self.commands.append(code)
        moving = self.pose != "flat"
        roll, pitch, yaw, raised_commands = {
            "flat": (0, 0, 0, ()), "turn": (0, 0, 40, ()),
            "left": (150, 0, 0, (1, 2)), "right": (-150, 0, 0, (3, 4)),
            "rear": (0, 150, 0, (2, 4)), "front": (0, -150, 0, (1, 3)),
        }[self.pose]
        if self.fault == "opposite" and self.pose == "left":
            raised_commands = (3, 4)
        if self.fault == "equal":
            raised_commands = ()
        if self.fault == "mixed":
            raised_commands = (1, 4)
        modes = 3 if self.high else 0
        if self.fault == "no_angle" and self.high:
            modes = 1
        if self.fault == "failsafe" and moving:
            modes |= 16
        flags = 6 if self.fault == "no_radio" else 0
        sensors = 1 if self.fault == "no_gyro" else 33
        count = 4 + int(moving and self.fault == "bus")
        idle = 1070 if self.fault == "idle" else 1080
        throttle = 1200 if moving and self.fault == "throttle" else 1000
        outputs = [idle + 36 * (i in raised_commands) if self.high else 1000
                   for i in (1, 2, 3, 4)]
        status = struct.pack("<HHHIBHHBBIB", 1000, count, sensors, modes, 0, 40, 0, 0, 25, flags, 0)
        payload = {
            1: bytes([0, 1, 43]),
            4: b"ESPF" + bytes(4) + b"\x05ESP32" + bytes(40),
            36: struct.pack("<I", 1),
            42: bytes([3, 0]),
            90: struct.pack("<BBBBH", 1, 2, 1, 0, 50),
            101: status,
            104: struct.pack("<4H", *outputs),
            105: struct.pack("<6H", 1500, 1500, 1500, throttle, 2000 if self.high else 1000, 1000),
            108: struct.pack("<hhh", roll, pitch, yaw),
            131: struct.pack("<HHHB", idle, 2000, 1000, 4),
        }[code]
        if self.fault == "short" and moving and code == 108:
            payload = payload[:1]
        if code == 1:
            self.chunks.append(b"boot $M>\x00\x01\xff")
        body = bytes([len(payload), code]) + payload
        self.chunks.extend([b"$M>" + body[:1], body[1:] + bytes([reduce(xor, body)])])
        return len(request)

    def run(self, check):
        log = io.StringIO()
        with contextlib.ExitStack() as stack:
            stack.enter_context(contextlib.redirect_stdout(log))
            stack.enter_context(patch("builtins.print", self.prompt))
            stack.enter_context(patch.object(msp, "find_port", return_value="fake"))
            stack.enter_context(patch.object(msp, "serial_port", return_value=contextlib.nullcontext(self.fd)))
            stack.enter_context(patch.object(msp.os, "write", self.write))
            stack.enter_context(patch.object(msp.os, "read", lambda *_: self.chunks.pop(0)))
            stack.enter_context(patch.object(msp.select, "select", lambda *_: ([self.fd], [], [])))
            stack.enter_context(patch.object(msp.time, "monotonic", lambda: self.now))
            stack.enter_context(patch.object(msp.time, "sleep", self.sleep))
            result = msp.live("Test", check, radio=check != drone_check.bench)
        return result, log.getvalue()


class BenchTests(unittest.TestCase):
    def test_three_usb_checks(self):
        for check, expected in [
            (drone_check.bench, "three movement directions"),
            (swa_check.bench, "Observed arm and disarm"),
            (tilt_check.run, "all four poses"),
        ]:
            with self.subTest(check=check):
                board = FakeBoard()
                result, log = board.run(check)
                self.assertEqual(result, 0, log)
                self.assertIn(expected, log)
                self.assertFalse(board.high)
                self.assertIn(101, board.commands)

    def test_tilt_faults(self):
        cases = {
            "opposite": "OPPOSITE", "equal": "unclear", "mixed": "unclear",
            "no_angle": "ANGLE is inactive", "failsafe": "Unexpected status",
            "bus": "I2C count changed", "idle": "assumes the recorded",
            "throttle": "Throttle must stay", "short": "Short USB response",
            "no_radio": "FAILSAFE RX_FAILSAFE", "no_gyro": "missing",
        }
        for scenario, expected in cases.items():
            with self.subTest(fault=scenario):
                result, log = FakeBoard(scenario).run(tilt_check.run)
                self.assertNotEqual(result, 0)
                self.assertIn(expected, log)
                self.assertIn("SwA OFF", log)
                self.assertNotIn("in all four poses", log)

    def test_reject_all_other_message_ids(self):
        allowed = {1, 4, 36, 42, 90, 101, 104, 105, 108, 131}
        self.assertEqual(msp.READ_QUERIES, allowed)
        for query in set(range(256)) - allowed:
            with self.assertRaises(ValueError):
                msp.ask(-1, query)

    def test_cancel_before_port_detection(self):
        with patch("builtins.input", return_value="no"), patch.object(msp, "ports") as ports:
            with contextlib.redirect_stdout(io.StringIO()), self.assertRaises(msp.Stop):
                msp.find_port(True)
            ports.assert_not_called()

    def test_heading_wrap(self):
        self.assertEqual(drone_check.delta(-160, 170), 30)

    def test_saved_summaries(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            replay.main()
        for expected in ("+26.0", "+34.0", "+51.0", "+47.5", "spread 40", "+13 us"):
            self.assertIn(expected, out.getvalue())


if __name__ == "__main__":
    unittest.main()
