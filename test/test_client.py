#! /usr/bin/env python3

import unittest
from unittest.mock import MagicMock

from serial import Serial

from aibus.client import AIBUS, AibusError
from aibus.protocol import AIBUS_ANSWER, MODE, PARAMETER


class TestAibusClient(unittest.TestCase):
    """The unittest for AIBUS client."""

    def setUp(self) -> None:
        self.client = AIBUS(transport=Serial(), unit=1)

    def tearDown(self) -> None:
        del self.client

    def test_make_request(self) -> None:
        self.assertEqual(bytes([129, 129, 82, 1, 0, 0, 83, 1]), self.client._make_request(command=MODE.READ, code=PARAMETER.HIAL, value=0))
        self.assertEqual(bytes([129, 129, 67, 1, 200, 0, 12, 2]), self.client._make_request(command=MODE.WRITE, code=PARAMETER.HIAL, value=200))
        self.assertIsInstance(self.client._make_request(command=MODE.READ, code=PARAMETER.HIAL, value=0), bytes)

    def test_parse_answer(self) -> None:
        self.assertEqual(AIBUS_ANSWER(PV=9001, SV=1000, MV=0, STATUS=117, DATA=200, CRC=40154), self.client._parse_answer(bytes([41, 35, 232, 3, 0, 117, 200, 0, 218, 156])))
        self.assertRaises(AibusError, lambda: self.client._parse_answer(bytes([])))                                             # if empty message
        self.assertRaises(AibusError, lambda: self.client._parse_answer(bytes([41, 35, 232, 3, 0, 117, 200, 0, 218, 155])))     # if checksum error
        self.assertIsInstance(self.client._parse_answer(bytes([41, 35, 232, 3, 0, 117, 200, 0, 218, 156])), AIBUS_ANSWER)

    def test_get_param(self) -> None:
        self.client._bus_exchange = MagicMock(return_value=bytes([41, 35, 232, 3, 0, 117, 232, 3, 250, 159]))
        self.assertEqual(AIBUS_ANSWER(PV=9001, SV=1000, MV=0, STATUS=117, DATA=1000, CRC=40954), self.client.get_param(code=PARAMETER.SV))
        self.assertIsInstance(self.client.get_param(code=PARAMETER.SV), AIBUS_ANSWER)

    def test_set_param(self) -> None:
        self.client._bus_exchange = MagicMock(return_value=bytes([41, 35, 244, 1, 0, 117, 244, 1, 18, 156]))
        self.assertEqual(AIBUS_ANSWER(PV=9001, SV=500, MV=0, STATUS=117, DATA=500, CRC=39954), self.client.set_param(code=PARAMETER.SV, value=500))
        self.assertIsInstance(self.client.set_param(code=PARAMETER.SV, value=500), AIBUS_ANSWER)


if __name__ == "__main__":
    unittest.main()
