import pytest
from stegsecret.stego.codec import build_payload, parse_payload, bits_to_bytes, HEADER_SIZE
from stegsecret.stego.lsb import LSB
from stegsecret.stego.permute import generate_positions
from stegsecret.stego.errors import LSBError, MagicError


def test_set_get_lsb_basic():
    lsb = LSB([10])
    assert lsb._get_lsb(10) == 0
    assert lsb._get_lsb(11) == 1
    assert lsb._set_lsb(10, 1) == 11
    assert lsb._set_lsb(11, 0) == 10


def test_embed_reveal_roundtrip_without_password():
    # 1000 channels => 1000 bits capacity => 125 bytes payload capacity
    channels = [123] * 1000
    msg = b"hola mundo"
    payload = build_payload(msg)

    steg_channels = LSB(channels, payload).embed_bits()

    # Extract using sequential positions
    positions = list(range(len(steg_channels)))
    lsb2 = LSB(steg_channels)

    header_positions = positions[: HEADER_SIZE * 8]
    total_bits = lsb2.extract_total_payload_bits_from_header(header_positions)
    payload_bits = lsb2.extract_bits(total_bits, positions)
    payload_bytes = bits_to_bytes(payload_bits)

    assert parse_payload(payload_bytes) == msg


def test_embed_reveal_roundtrip_with_password():
    channels = [200] * 5000
    msg = b"secreto"
    payload = build_payload(msg)

    positions = generate_positions(len(channels), "clave")
    steg_channels = LSB(channels, payload).embed_bits(positions)

    lsb2 = LSB(steg_channels)
    header_positions = positions[: HEADER_SIZE * 8]
    total_bits = lsb2.extract_total_payload_bits_from_header(header_positions)
    payload_bits = lsb2.extract_bits(total_bits, positions)
    payload_bytes = bits_to_bytes(payload_bits)

    assert parse_payload(payload_bytes) == msg


def test_reveal_with_wrong_password_fails_magic():
    channels = [77] * 5000
    msg = b"secreto"
    payload = build_payload(msg)

    pos_good = generate_positions(len(channels), "clave-buena")
    steg_channels = LSB(channels, payload).embed_bits(pos_good)

    pos_bad = generate_positions(len(channels), "clave-mala")
    lsb2 = LSB(steg_channels)

    header_positions = pos_bad[: HEADER_SIZE * 8]
    with pytest.raises(MagicError):
        lsb2.extract_total_payload_bits_from_header(header_positions)


def test_embed_raises_if_image_too_small():
    channels = [1] * 50  # 50 bits => 6 bytes payload capacity (trunc)
    msg = b"hola mundo"  # 9 bytes + header 8 = 17 bytes payload => 136 bits
    payload = build_payload(msg)

    with pytest.raises(LSBError):
        LSB(channels, payload).embed_bits()