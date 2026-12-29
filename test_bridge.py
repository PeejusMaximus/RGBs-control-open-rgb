# SPDX-License-Identifier: GPL-2.0-or-later
"""Hardware-free tests for prime_mini_bridge. Run: python3 -m unittest -v"""

import unittest

import prime_mini_bridge as bridge


def e131_packet(universe=1, rgb=b"\x00\x00\x00", length=129):
    """Build a minimal E1.31 packet that the bridge should accept."""
    packet = bytearray(length)
    packet[4:16] = b"ASC-E1.17\0\0\0"
    packet[113:115] = universe.to_bytes(2, "big")
    packet[125] = 0
    packet[126:129] = rgb
    return bytes(packet)


class ParseE131Tests(unittest.TestCase):
    def test_reads_first_three_channels(self):
        packet = e131_packet(rgb=b"\x12\x34\x56")
        self.assertEqual(bridge.parse_e131(packet, 1), b"\x12\x34\x56")

    def test_reads_channels_from_a_full_universe_packet(self):
        # OpenRGB can send packets longer than the 129-byte minimum (a full
        # universe is 638 bytes); the first three channels still parse.
        packet = e131_packet(rgb=b"\x01\x02\x03", length=638)
        self.assertEqual(bridge.parse_e131(packet, 1), b"\x01\x02\x03")

    def test_ignores_other_universes(self):
        self.assertIsNone(bridge.parse_e131(e131_packet(universe=2), 1))

    def test_ignores_short_packets(self):
        self.assertIsNone(bridge.parse_e131(b"\x00" * 128, 1))

    def test_ignores_other_protocols(self):
        packet = bytearray(e131_packet())
        packet[4:16] = b"ASC-E1.31\0\0\0"
        self.assertIsNone(bridge.parse_e131(bytes(packet), 1))

    def test_ignores_nonzero_byte_125(self):
        packet = bytearray(e131_packet())
        packet[125] = 1
        self.assertIsNone(bridge.parse_e131(bytes(packet), 1))


class RainbowColorTests(unittest.TestCase):
    def test_starts_at_red(self):
        self.assertEqual(bridge.rainbow_color(0.0, 5.0), b"\xff\x00\x00")

    def test_third_of_cycle_is_green(self):
        self.assertEqual(bridge.rainbow_color(5.0 / 3, 5.0), b"\x00\xff\x00")

    def test_half_cycle_is_cyan(self):
        self.assertEqual(bridge.rainbow_color(2.5, 5.0), b"\x00\xff\xff")

    def test_two_thirds_is_blue(self):
        self.assertEqual(bridge.rainbow_color(10.0 / 3, 5.0), b"\x00\x00\xff")

    def test_wraps_around(self):
        self.assertEqual(bridge.rainbow_color(5.0, 5.0), b"\xff\x00\x00")


class SetColorTests(unittest.TestCase):
    def test_dry_run_needs_no_hardware(self):
        # Must return without raising even when no mouse is present.
        bridge.set_color(b"\xff\x00\x00", dry=True)

    def test_stale_cache_is_cleared_when_open_fails(self):
        # After a reconnect the mouse may get a different hidraw node; a cached
        # path that no longer opens must be dropped, not retried forever.
        bridge._device = "/dev/hidraw-does-not-exist"
        with self.assertRaises(OSError):
            bridge.set_color(b"\xff\x00\x00")
        self.assertIsNone(bridge._device)


if __name__ == "__main__":
    unittest.main()
