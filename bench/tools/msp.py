"""Query-only serial transport for the ESP-FC 120a1a6 bench checks (Linux).

Only empty MSPv1 requests are sent. Opening a USB port can reset the board.
Layout sources and limits are listed in the bench guide.
"""
import contextlib
import errno
import fcntl
from functools import reduce
import glob
import grp
from operator import xor
import os
from pathlib import Path
import select
import stat
import struct
import termios
import time
import tty
from typing import NamedTuple


# API, board, features, mixer, advanced settings, status, motor commands,
# RC channels, attitude, motor settings. No CLI or "SET" messages.
READ_QUERIES = frozenset((1, 4, 36, 42, 90, 101, 104, 105, 108, 131))


class Stop(Exception):
    """No further action is appropriate for the observed state."""


FLAGS = ("NO_GYRO FAILSAFE RX_FAILSAFE BAD_RX_RECOVERY BOXFAILSAFE RUNAWAY "
         "CRASH_DETECTED THROTTLE ANGLE BOOT_GRACE_TIME NOPREARM LOAD CALIBRATING "
         "CLI CMS_MENU BST MSP PARALYZE GPS RESC RPMFILTER REBOOT_REQUIRED "
         "DSHOT_BITBANG ACC_CALIBRATION MOTOR_PROTOCOL ARM_SWITCH").split()

def blocks(mask):
    return ' '.join(FLAGS[i] if i < len(FLAGS) else 'BIT_'+str(i)
                    for i in range(32) if mask & 1 << i) or 'none'

def ports():
    return {p for kind in ('ttyUSB','ttyACM') for p in glob.glob('/dev/'+kind+'[0-9]*')
            if os.path.exists(p) and stat.S_ISCHR(os.stat(p).st_mode)}

def usb_ids():
    found = {}
    for dev in Path('/sys/bus/usb/devices').glob('*'):
        try:
            found[dev.name] = (dev/'idVendor').read_text().strip()+'–'+(dev/'idProduct').read_text().strip()
        except OSError:
            pass
    return found

def find_port(radio):
    print("1. Close Configurator and any serial monitor. Start with USB unplugged.")
    print("2. Remove all propellers and loose nuts. Unplug and move the flight pack away.")
    print("3. No motor power, external supply or backfeed path. Use USB only.")
    if radio:
        print("4. Use a verified USB-only receiver supply. Radio ON, SwA OFF, throttle DOWN.")
        print("   SwA will arm the board. This program cannot disarm it. Never raise throttle.")
    else:
        print("4. Radio OFF. Keep the board still and flat with the nose away from you.")
    print("The program cannot detect propellers or a connected battery.")
    if input("Type yes to confirm with USB still unplugged: ").strip().lower() != 'yes':
        raise Stop("Cancelled.")
    before, devices = ports(), usb_ids()
    print('\nNow plug ONLY the ESP32 into USB. Waiting up to 30 seconds…',flush=True)
    end = time.monotonic()+30
    while time.monotonic()<end:
        if ports()-before:
            time.sleep(.7)
            new=ports()-before
            if len(new)>1:
                raise Stop('More than one new serial device. Connect only the ESP32 and retry.')
            if new:
                return new.pop()
        time.sleep(.15)
    extra=[v for k,v in usb_ids().items() if devices.get(k)!=v]
    if extra:
        raise Stop('Linux detected USB '+', '.join(extra)+' but no new ttyUSB or ttyACM serial port.')
    raise Stop('No new USB device appeared. Check the data cable and use the same USB socket that worked with Betaflight.')

@contextlib.contextmanager
def serial_port(path):
    print('Linux found',path,flush=True)
    try:
        fd=os.open(path,os.O_RDWR|os.O_NOCTTY|os.O_NONBLOCK|os.O_NOFOLLOW)
    except PermissionError:
        group=grp.getgrgid(os.stat(path).st_gid).gr_name
        raise Stop('Linux denied port access. Port group = '+group+'. Do not use sudo.')
    except OSError as e:
        if e.errno in (errno.EBUSY,errno.EAGAIN):
            raise Stop('Port in use. Close Betaflight, serial monitors and browser tabs using it.')
        raise
    old=None
    try:
        try:
            fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
            fcntl.ioctl(fd,termios.TIOCEXCL)
        except OSError:
            raise Stop('Could not reserve the port. Close other serial apps and try again.')
        old=termios.tcgetattr(fd)
        tty.setraw(fd,termios.TCSANOW)
        cfg=termios.tcgetattr(fd)
        cfg[2] = (cfg[2] | termios.CLOCAL | termios.CREAD) & ~termios.CRTSCTS
        cfg[4]=cfg[5]=termios.B115200
        termios.tcsetattr(fd,termios.TCSANOW,cfg)
        # Leave reset and boot-select lines inactive on common ESP32 USB bridges.
        with contextlib.suppress(OSError):
            fcntl.ioctl(fd,termios.TIOCMBIC,struct.pack('I',termios.TIOCM_DTR|termios.TIOCM_RTS))
        time.sleep(2.2)
        termios.tcflush(fd,termios.TCIFLUSH)
        yield fd
    finally:
        if old:
            with contextlib.suppress(OSError,termios.error):
                termios.tcsetattr(fd,termios.TCSANOW,old)
        os.close(fd)

def ask(fd,code,timeout=.4):
    if code not in READ_QUERIES:
        raise ValueError('Unsupported query')
    msg=b'$M<'+bytes([0,code,code])
    if os.write(fd,msg)!=len(msg):
        raise Stop('USB query interrupted.')
    buf=bytearray()
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        if not select.select([fd],[],[],max(0,end-time.monotonic()))[0]:
            break
        part=os.read(fd,512)
        if not part:
            raise Stop('USB disconnected.')
        buf.extend(part)
        while len(buf)>=6:
            if buf[:3]==b'$M!' and buf[4]==code and buf[3]==0 and buf[5]==code:
                raise Stop('Firmware rejected query '+str(code)+'. No settings were changed.')
            if buf[:3]!=b'$M>' or buf[3]>200 or buf[4]!=code:
                del buf[:1]
                continue
            n=buf[3]+6
            if len(buf)<n:
                break
            if reduce(xor,buf[3:n],0)==0:
                return bytes(buf[5:n-1])
            del buf[:1]
    raise TimeoutError('No valid ESP-FC reply to USB query '+str(code))


def read_values(fd, code, fmt):
    raw = ask(fd, code)
    if len(raw) < struct.calcsize(fmt):
        raise Stop(f'Short USB response for query {code}. Close other serial apps.')
    return struct.unpack_from(fmt, raw)


def identify(fd):
    for attempt in range(5):
        try:
            api = ask(fd, 1)
            break
        except TimeoutError:
            if attempt == 4:
                raise Stop('No ESP-FC reply. Check the cable and close Betaflight.')
            time.sleep(.35)
    info = ask(fd, 4)
    if api[1:3] != bytes([1, 43]) or len(info) < 9 or info[9:9+info[8]].upper() != b'ESP32':
        raise Stop('This helper expects the ESP32 with API 1.43. Check the board and firmware.')
    print('ESP32 connected. Keep it flat and still.', flush=True)


class Frame(NamedTuple):
    roll: float
    pitch: float
    motors: tuple
    rc: tuple
    modes: int
    flags: int
    errors: int

    @property
    def armed(self):
        return bool(self.modes & 1)

    @property
    def angle(self):
        return bool(self.modes & 2)


def sample(fd):
    status = ask(fd, 101)
    if len(status) < 21 or status[15] != 0:
        raise Stop('Unexpected ESP-FC status format.')
    errors, sensors, modes = struct.unpack_from('<HHI', status, 2)
    flags, = struct.unpack_from('<I', status, 17)
    if sensors & 33 != 33:
        raise Stop('Gyro or accelerometer missing.')
    r, p, _ = read_values(fd, 108, '<hhh')
    motors = read_values(fd, 104, '<4H')
    rc = read_values(fd, 105, '<5H')
    return Frame(r/10, p/10, motors, rc, modes, flags, errors)


def describe(f):
    return (f'roll {f.roll:+.1f} pitch {f.pitch:+.1f} | M1-M4 '
            + ' '.join(map(str, f.motors))
            + f' | R/P/Y/T/AUX1 {f.rc} | flags {f.flags:#x} {blocks(f.flags)} | I2C {f.errors}')


def check_profile(fd, *, exact_idle=True):
    """Guard the four-channel, standard Quad X profile used for this project."""
    idle, top, low, count = read_values(fd, 131, '<HHHB')
    _, _, asynchronous, protocol, rate = read_values(fd, 90, '<BBBBH')
    mixer, reverse = read_values(fd, 42, '<BB')
    features, = read_values(fd, 36, '<I')
    motor_stop = bool(features & (1 << 4))
    print(f'Outputs {count} | mixer {mixer} | reverse {reverse} | protocol {protocol}')
    print(f'Rate {rate} Hz | asynchronous {asynchronous} | motor stop {motor_stop}')
    print(f'Disarmed {low} | armed idle {idle} | maximum {top} (microseconds)')
    observed = count, mixer, reverse, asynchronous, protocol, rate, motor_stop, low, top
    if observed != (4, 3, 0, 1, 0, 50, False, 1000, 2000) or not low < idle < top:
        raise Stop("Different setup. Review bench/README.md. Do not copy settings to pass.")
    if exact_idle and idle != 1080:
        raise Stop("This check assumes the recorded 1080 idle. Do not retune just to run it.")
    return low, idle, top


def live(title, run, radio=True):
    """All error paths leave disarming to the operator."""
    print(title, '/ ESP-FC 0.2.1 / USB ONLY / Linux')
    try:
        with serial_port(find_port(radio)) as fd:
            identify(fd)
            return run(fd)
    except (Stop, OSError, termios.error, KeyboardInterrupt, EOFError) as exc:
        print("STOP. SwA OFF now. Keep throttle down and the battery unplugged.")
        print(str(exc) or "Test interrupted.")
        return 1
    finally:
        print("SwA OFF. Unplug USB. Leave props off and battery disconnected.")
