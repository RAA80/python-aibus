#! /usr/bin/env python3

"""Реализация класса клиента для работы устройствами по протоколу AIBUS."""

from __future__ import annotations

import logging
from struct import pack, unpack
from typing import TYPE_CHECKING

from aibus.protocol import AIBUS_ANSWER, MODE

if TYPE_CHECKING:
    from serial import Serial

_logger = logging.getLogger(__name__)
_logger.addHandler(logging.NullHandler())


class AibusError(Exception):
    pass


class AIBUS:
    """Класс клиента для для работы устройствами по протоколу AIBUS."""

    def __init__(self, transport: Serial, unit: int) -> None:
        """Инициализация класса клиента для работы с устройствами AIBUS.

        Args:
            transport: Тип используемого транспорта
            unit: Адрес устройства (0...80)

        """

        self._socket = transport
        self._unit = unit

    def __del__(self) -> None:
        """Закрытие соединения с устройством при удалении объекта."""

        if hasattr(self, "_socket"):
            self._socket.close()

    def _bus_exchange(self, packet: bytes) -> bytes:
        """Обмен по интерфейсу."""

        self._socket.reset_input_buffer()
        self._socket.reset_output_buffer()

        _logger.debug("Send frame: %r", list(packet))

        self._socket.write(packet)
        answer = self._socket.read(10)

        _logger.debug("Recv frame: %r", list(answer))

        return answer

    def _make_request(self, command: MODE, code: int, value: int) -> bytes:
        """Формирование пакета для записи."""

        packet = pack("<H2BH", (self._unit + 0x80) * 257, command, code, value)
        crc = (code * 256 + command + self._unit + value) & 0xFFFF

        return bytes([*packet, *crc.to_bytes(2, "little")])

    def _parse_answer(self, buffer: bytes) -> AIBUS_ANSWER:
        """Расшифровка прочитанного пакета."""

        if not buffer:
            msg = "Invalid message format"
            raise AibusError(msg)

        pv, sv, mv, status, data, crc = unpack("<2H2B2H", buffer)

        if crc != (pv + sv + mv + status * 256 + data + self._unit) & 0xFFFF:
            msg = "Invalid message checksum"
            raise AibusError(msg)

        return AIBUS_ANSWER(PV=pv, SV=sv, MV=mv, STATUS=status, DATA=data, CRC=crc)

    def _execute(self, command: MODE, code: int, value: int = 0) -> AIBUS_ANSWER:
        """Выполнение команды и получение ответа."""

        request = self._make_request(command, code, value)
        answer = self._bus_exchange(request)
        return self._parse_answer(answer)

    def get_param(self, code: int) -> AIBUS_ANSWER:
        """Чтение значения параметра."""

        return self._execute(MODE.READ, code)

    def set_param(self, code: int, value: int) -> AIBUS_ANSWER:
        """Запись нового значения параметра."""

        return self._execute(MODE.WRITE, code, value)


__all__ = ["AIBUS"]
