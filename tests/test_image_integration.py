from PIL import Image
from stegsecret.io import load_image, save_image
from stegsecret.stego.codec import build_payload, parse_payload, bits_to_bytes, HEADER_SIZE
from stegsecret.stego.lsb import LSB
from stegsecret.stego.permute import generate_positions


def test_hide_and_reveal_using_real_png(tmp_path):
    # Create a small RGB image
    img_path = tmp_path / "in.png"
    out_path = tmp_path / "out.png"

    img = Image.new("RGB", (128, 128), (120, 50, 200))
    img.save(img_path)

    channels, size, mode = load_image(str(img_path))

    msg = b"hola desde png"
    payload = build_payload(msg)

    positions = generate_positions(len(channels), "clave")
    steg_channels = LSB(channels, payload).embed_bits(positions)

    save_image(str(out_path), steg_channels, size, mode)

    # Reload and reveal
    channels2, size2, mode2 = load_image(str(out_path))
    positions2 = generate_positions(len(channels2), "clave")

    lsb2 = LSB(channels2)
    header_positions = positions2[: HEADER_SIZE * 8]
    total_bits = lsb2.extract_total_payload_bits_from_header(header_positions)
    payload_bits = lsb2.extract_bits(total_bits, positions2)
    payload_bytes = bits_to_bytes(payload_bits)

    assert parse_payload(payload_bytes) == msg