#! /usr/bin/env python3

"""Проверка работы всех функций."""

import logging

from serial import Serial

from aibus.client import AIBUS
from aibus.protocol import PARAMETER

logging.basicConfig(level=logging.INFO)


if __name__ == "__main__":
    transport = Serial(port="COM5", stopbits=2, timeout=1.0)
    client = AIBUS(transport=transport, unit=1)

    print(client.get_param(code=PARAMETER.SV))
    print(client.set_param(code=PARAMETER.SV, value=1000))
