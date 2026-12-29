#!/usr/bin/env python3
"""Let an installed OpenRGB color a wired SteelSeries Prime Mini.

OpenRGB sends a virtual E1.31 light to this script on localhost, and the script
writes that color to the mouse. Standard library only, Linux only.
With --rainbow the script cycles the mouse through the colors by itself and
ignores OpenRGB. Protocol for the mouse as documented by rivalcfg.

SPDX-License-Identifier: GPL-2.0-or-later
"""

import argparse
import colorsys
import glob
import os
import socket
import sys
import time

HID_ID = "0003:00001038:0000184D"  # bus : vendor : product
INTERFACE = "03"
E131_PORT = 5568

_device = None  # cached /dev/hidraw node; re-searched after an error


def find_mouse():
    """Return the /dev/hidraw node of the mouse's control interface, or None."""
    for node in glob.glob("/sys/class/hidraw/hidraw*"):
        try:
            with open(os.path.join(node, "device", "uevent")) as f:
                if "HID_ID=" + HID_ID not in f.read().upper():
                    continue
            usb_interface = os.path.dirname(
                os.path.realpath(os.path.join(node, "device"))
            )
            with open(os.path.join(usb_interface, "bInterfaceNumber")) as f:
                if f.read().strip() == INTERFACE:
                    return "/dev/" + os.path.basename(node)
        except OSError:
            continue
    return None


def set_color(rgb, device=None, dry=False):
    global _device
    if dry:
        return
    path = device or _device
    if path is None:
        path = _device = find_mouse()
    if path is None:
        raise OSError("Prime Mini not found, is it plugged in?")
    try:
        fd = os.open(path, os.O_WRONLY)
        try:
            os.write(fd, bytes([0x00, 0x21, 0x00]) + rgb)  # report ID, command, color
        finally:
            os.close(fd)
    except OSError:
        _device = None  # node may be gone after a reconnect
        raise


def parse_e131(packet, universe):
    """Return the first three channels of an E1.31 data packet, or None."""
    if len(packet) < 129 or packet[4:16] != b"ASC-E1.17\0\0\0":
        return None
    if int.from_bytes(packet[113:115], "big") != universe or packet[125] != 0:
        return None
    return bytes(packet[126:129])


def rainbow_color(elapsed, period):
    """Return the color at this point of a cycle lasting `period` seconds."""
    rgb = colorsys.hsv_to_rgb((elapsed / period) % 1.0, 1.0, 1.0)
    return bytes(round(c * 255) for c in rgb)


def run_rainbow(period, device=None, dry=False):
    print(
        f"Rainbow running, {period:g} seconds per cycle."
        + (
            " Dry run, colors are printed not written."
            if dry
            else " Press Ctrl+C to stop."
        )
    )
    start = time.monotonic()
    last_print = 0.0
    while True:
        try:
            rgb = rainbow_color(time.monotonic() - start, period)
            if dry and time.monotonic() - last_print >= 1.0:
                print("Would set #" + rgb.hex())
                last_print = time.monotonic()
            set_color(rgb, device, dry)
            time.sleep(0.033)
        except OSError as error:
            print(error, file=sys.stderr)
            time.sleep(2)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--universe", type=int, default=1)
    parser.add_argument("--device", help="hidraw node to use instead of searching")
    parser.add_argument(
        "--rainbow",
        action="store_true",
        help="cycle through the colors instead of following OpenRGB",
    )
    parser.add_argument(
        "--period",
        type=float,
        default=5.0,
        help="seconds per rainbow cycle (default: 5)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="print colors instead of writing to the mouse",
    )
    args = parser.parse_args()
    if args.period <= 0:
        parser.error("--period must be greater than 0")
    if args.rainbow:
        run_rainbow(args.period, args.device, args.dry_run)

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("127.0.0.1", E131_PORT))
    sock.settimeout(0.05)
    print(
        f"Waiting for OpenRGB on 127.0.0.1:{E131_PORT}, universe {args.universe}"
        + (" (dry run)" if args.dry_run else "")
    )

    wanted = shown = None
    next_write = 0.0
    while True:
        try:
            color = parse_e131(sock.recv(1024), args.universe)
            if color is not None:
                wanted = color
        except socket.timeout:
            pass

        # Write only changes, at most about 30 a second
        now = time.monotonic()
        if wanted != shown and now >= next_write:
            try:
                set_color(wanted, args.device, args.dry_run)
                shown = wanted
                next_write = now + 0.033
                verb = "Would set" if args.dry_run else "Color set to"
                print(verb + " #" + wanted.hex())
            except OSError as error:
                print(error, file=sys.stderr)
                next_write = now + 2


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(line_buffering=True)
        main()
    except KeyboardInterrupt:
        pass
