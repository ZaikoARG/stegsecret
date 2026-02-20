from __future__ import annotations

from collections.abc import Iterable, Iterator

from .errors import MagicError

MAGIC = b"STEG"
HEADER_SIZE = 8  # 4 (MAGIC) + 4 (LEN)


def build_payload(data: bytes) -> bytes:
    return MAGIC + len(data).to_bytes(4, "big") + data


def verify_header(data: bytes) -> None:
    if len(data) < HEADER_SIZE:
        raise MagicError("Payload too short (missing header)")
    if data[:4] != MAGIC:
        raise MagicError("No hidden message found (invalid MAGIC)")


def parse_payload(data: bytes) -> bytes:
    verify_header(data)

    message_length = int.from_bytes(data[4:8], "big")
    if message_length > len(data) - HEADER_SIZE:
        raise MagicError("The message is not completed (LEN exceeds available bytes)")

    return data[8: 8 + message_length]


def bytes_to_bits(data: bytes) -> Iterator[int]:
    for byte in data:
        for i in range(7, -1, -1):
            yield (byte >> i) & 1


def bits_to_bytes(bits: Iterable[int]) -> bytes:
    out = bytearray()
    current = 0
    count = 0

    for bit in bits:
        if bit not in (0, 1):
            raise ValueError(f"Invalid bit: {bit} (it must be 0 or 1)")

        current = (current << 1) | bit
        count += 1

        if count == 8:
            out.append(current)
            current = 0
            count = 0

    if count != 0:
        raise ValueError("Bits quantity is not multiple of 8 (stream corrupt or truncated)")

    return bytes(out)