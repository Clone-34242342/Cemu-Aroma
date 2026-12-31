"""Send timed virtual GamePad input to Cemu over its loopback DSU controller API."""

import argparse
import math
import re
import socket
import struct
import time
import zlib
from pathlib import Path

VERSION = 1001
INFO = 0x100001
DATA = 0x100002
BUTTONS = {
    "minus": 0, "plus": 3,
    "up": 4, "right": 5, "down": 6, "left": 7,
    "zl": 8, "zr": 9, "l": 10, "r": 11,
    "x": 12, "a": 13, "b": 14, "y": 15,
}


def packet(kind, payload):
    data = bytearray(struct.pack("<4sHHIII", b"DSUS", VERSION, len(payload) + 4, 0, 1, kind))
    data.extend(payload)
    struct.pack_into("<I", data, 8, zlib.crc32(data))
    return data


def serve(port, mask, duration, trigger, log, timeout, control_file=None):
    info = struct.pack("<4B6s2B", 0, 2, 3, 1, b"\x02\0\0\0\0\x01", 5, 1)
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
        server.bind(("127.0.0.1", port))
        server.settimeout(1 / 60)
        clients = {}
        stop = None
        deadline = time.monotonic() + timeout
        next_log_check = 0
        triggered = trigger is None
        offset = log.stat().st_size if log and log.exists() else 0
        sequence = 0
        while stop is None or time.monotonic() < stop + 0.5:
            try:
                request, address = server.recvfrom(256)
            except TimeoutError:
                request = b""
            if len(request) >= 20 and request.startswith(b"DSUC"):
                kind, = struct.unpack_from("<I", request, 16)
                if kind == INFO:
                    server.sendto(packet(INFO, info), address)
                elif kind == DATA:
                    clients[address] = time.monotonic()
            now = time.monotonic()
            if stop is None and now >= deadline:
                raise SystemExit("Timed out waiting for Cemu or the log trigger")
            if not triggered and now >= next_log_check:
                triggered = bool(trigger.search(read_log(log, offset)))
                next_log_check = now + 0.1
            if control_file is None and stop is None and clients and triggered:
                print("Holding virtual GamePad input", flush=True)
                stop = now + duration
            if control_file is not None:
                try:
                    names = control_file.read_text().split()
                    buttons = sum(1 << BUTTONS[name] for name in set(names))
                except (FileNotFoundError, KeyError):
                    buttons = 0
            else:
                buttons = mask if stop is not None and now < stop else 0
            sequence = (sequence + 1) & 0xffffffff
            analog = [255 if buttons & (1 << bit) else 0 for bit in (7, 6, 5, 4, 15, 14, 13, 12, 11, 10, 9, 8)]
            state = struct.pack("<I20B12xQ6f", sequence, buttons & 255, buttons >> 8,
                                0, 0, 128, 128, 128, 128, *analog,
                                time.monotonic_ns() // 1000, 0, 0, 1, 0, 0, 0)
            for address, seen in list(clients.items()):
                if now - seen > 5:
                    del clients[address]
                else:
                    server.sendto(packet(DATA, info + state), address)


def read_log(path, offset):
    if not path.exists():
        return ""
    if path.stat().st_size < offset:
        offset = 0
    with path.open(errors="replace") as stream:
        stream.seek(offset)
        return stream.read()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("buttons", choices=BUTTONS, nargs="+")
    parser.add_argument("--seconds", type=float, default=5)
    parser.add_argument("--port", type=int, default=26761)
    parser.add_argument("--control-file", type=Path, help="Read currently held buttons from this file")
    parser.add_argument("--timeout", type=float, default=90)
    parser.add_argument("--when", type=re.compile, help="Wait for this pattern in new log output")
    parser.add_argument("--log", type=Path)
    args = parser.parse_args()
    if not math.isfinite(args.seconds) or args.seconds <= 0:
        parser.error("--seconds must be finite and positive")
    if not math.isfinite(args.timeout) or args.timeout <= 0:
        parser.error("--timeout must be finite and positive")
    if args.when and not args.log:
        parser.error("--when requires --log")
    mask = sum(1 << BUTTONS[button] for button in set(args.buttons))
    serve(args.port, mask, args.seconds, args.when, args.log, args.timeout, args.control_file)


if __name__ == "__main__":
    main()
