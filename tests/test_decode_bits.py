# SPDX-FileCopyrightText: 2026 Shantanu
#
# SPDX-License-Identifier: MIT

import sys
import types
import unittest
from unittest.mock import patch

pulseio_stub = types.ModuleType("pulseio")
pulseio_stub.PulseOut = type("PulseOut", (), {})
sys.modules.setdefault("pulseio", pulseio_stub)

# The module import requires the CircuitPython-only pulseio module above.
# ruff: noqa: E402
import adafruit_irremote


class NonIterablePulses:
    def __len__(self):
        return 400

    def __iter__(self):
        raise AssertionError("oversized pulses were copied before rejection")


class DecodeBitsMemoryTests(unittest.TestCase):
    def test_rejects_oversized_input_before_copying(self):
        pulses = NonIterablePulses()
        memory = types.SimpleNamespace(mem_free=lambda: 8192)
        with patch.object(adafruit_irremote, "gc", memory, create=True):
            with self.assertRaises(adafruit_irremote.FailedToDecode) as context:
                adafruit_irremote.decode_bits(pulses)

        self.assertEqual(context.exception.args[0].reason, "Too long")
        self.assertIs(context.exception.args[0].pulses, pulses)

    def test_decodes_a_normal_nec_style_message(self):
        bits = [int(bit) for bit in f"{0xA5:08b}"]
        pulses = [9000, 4500]
        for bit in bits:
            pulses.extend((560, 1690 if bit else 560))
        pulses.append(560)

        memory = types.SimpleNamespace(mem_free=lambda: 8192)
        with patch.object(adafruit_irremote, "gc", memory, create=True):
            decoded = adafruit_irremote.decode_bits(pulses)

        self.assertEqual(decoded.code, (0xA5,))


if __name__ == "__main__":
    unittest.main()
