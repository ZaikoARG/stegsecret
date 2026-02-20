from __future__ import annotations

from .codec import bytes_to_bits, bits_to_bytes, verify_header, HEADER_SIZE
from .errors import LSBError, MagicError


class LSB:
    def __init__(self, image_channels: list[int], payload: bytes | None = None) -> None:
        self.image_channels = image_channels
        self.payload = payload

    def calculate_capacity(self) -> int:
        # capacity in bits when using 1 LSB per channel
        return len(self.image_channels)

    def _set_lsb(self, value: int, bit: int) -> int:
        return (value & 0b11111110) | bit

    def _get_lsb(self, value: int) -> int:
        return value & 1

    def embed_bits(self, positions: list[int] | None = None) -> list[int]:
        if self.payload is None:
            raise LSBError("The payload is None")

        payload_bits = list(bytes_to_bits(self.payload))
        needed_bits = len(payload_bits)
        available_bits = self.calculate_capacity()

        if needed_bits > available_bits:
            raise LSBError("The image is too small for this payload")

        if positions is None:
            positions = list(range(available_bits))

        if len(positions) < needed_bits:
            raise LSBError("Positions list is shorter than needed payload bits")

        out = self.image_channels.copy()

        for bit, pos in zip(payload_bits, positions):
            out[pos] = self._set_lsb(out[pos], bit)

        return out

    def extract_total_payload_bits_from_header(self, header_positions: list[int]) -> int:
        """
        Reads HEADER_SIZE*8 bits from the image (using header_positions),
        reconstructs the header bytes, validates MAGIC, and returns:
            total_payload_bits = (HEADER_SIZE + message_length) * 8
        """
        expected_header_bits = HEADER_SIZE * 8
        if len(header_positions) < expected_header_bits:
            raise MagicError("Not enough positions to read the header")

        header_bits = [self._get_lsb(self.image_channels[pos]) for pos in header_positions[:expected_header_bits]]
        header = bits_to_bytes(header_bits)

        verify_header(header)  # validates MAGIC + min size
        message_length = int.from_bytes(header[4:8], "big")

        # total payload = header + message
        return (HEADER_SIZE + message_length) * 8

    def extract_bits(self, payload_bits_count: int, positions: list[int] | None = None) -> list[int]:
        """
        Extract payload_bits_count bits from image using the provided positions order.
        """
        available_bits = self.calculate_capacity()

        if payload_bits_count > available_bits:
            raise LSBError("Requested more bits than the image can provide")

        if positions is None:
            positions = list(range(available_bits))

        if len(positions) < payload_bits_count:
            raise LSBError("Positions list is shorter than requested bits")

        return [self._get_lsb(self.image_channels[pos]) for pos in positions[:payload_bits_count]]