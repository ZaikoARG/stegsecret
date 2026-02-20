import pytest
from stegsecret.stego.codec import (
    build_payload,
    parse_payload,
    bytes_to_bits,
    bits_to_bytes,
    MAGIC,
    HEADER_SIZE,
)
from stegsecret.stego.errors import MagicError


def test_build_and_parse_payload_roundtrip():
    msg = b"hola"
    payload = build_payload(msg)
    assert payload[:4] == MAGIC
    assert len(payload) == HEADER_SIZE + len(msg)
    assert parse_payload(payload) == msg


def test_parse_payload_rejects_bad_magic():
    bad = b"NOPE" + (4).to_bytes(4, "big") + b"hola"
    with pytest.raises(MagicError):
        parse_payload(bad)


def test_parse_payload_rejects_truncated():
    msg = b"hola"
    payload = build_payload(msg)
    truncated = payload[:-1]
    with pytest.raises(MagicError):
        parse_payload(truncated)


def test_bytes_bits_roundtrip():
    data = b"\x00\x01\x02\x7f\x80\xffhello"
    bits = list(bytes_to_bits(data))
    out = bits_to_bytes(bits)
    assert out == data


def test_bits_to_bytes_rejects_non_multiple_of_8():
    with pytest.raises(ValueError):
        bits_to_bytes([1, 0, 1])  # 3 bits


def test_bits_to_bytes_rejects_invalid_bit():
    with pytest.raises(ValueError):
        bits_to_bytes([0, 1, 2, 0, 1, 0, 1, 0])