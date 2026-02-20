from __future__ import annotations

from argparse import ArgumentParser, Namespace
from pathlib import Path

from .stego.codec import build_payload, parse_payload, bits_to_bytes, HEADER_SIZE
from .stego.errors import LSBError, MagicError
from .stego.lsb import LSB
from .stego.permute import generate_positions
from .io import load_image, save_image


def build_parser() -> ArgumentParser:
    parser = ArgumentParser(description="Steganography CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    # hide
    hide = sub.add_parser("hide", help="Hide a message in an image")
    hide.add_argument("-i", "--input", required=True, help="Input image path (PNG recommended)")
    hide.add_argument("-o", "--output", required=True, help="Output image path (PNG)")

    group = hide.add_mutually_exclusive_group(required=True)
    group.add_argument("-m", "--message", help="Message string to hide (utf-8)")
    group.add_argument("-mf", "--message-file", help="Path to a file to hide (binary)")

    hide.add_argument("-p", "--password", help="Password/seed (optional)")

    # reveal
    reveal = sub.add_parser("reveal", help="Reveal a message from an image")
    reveal.add_argument("-i", "--input", required=True, help="Input image path")
    reveal.add_argument("-p", "--password", help="Password/seed (optional)")
    reveal.add_argument("-o", "--output", required=False, help="Output message file path (optional)")
    reveal.add_argument(
        "--raw",
        action="store_true",
        help="Do not decode as UTF-8; output raw bytes (repr if printing to terminal).",
    )

    # capacity
    capacity = sub.add_parser("capacity", help="Show max storable bytes for an image")
    capacity.add_argument("-i", "--input", required=True, help="Input image path")

    return parser


def format_size(num_bytes: int) -> str:
    units = ["B", "KB", "MB", "GB", "TB"]
    size = float(num_bytes)
    for i, unit in enumerate(units):
        if size < 1024 or i == len(units) - 1:
            return f"{size:.2f} {unit}"
        size /= 1024
    return f"{num_bytes} B"


def hide_cmd(parser: ArgumentParser, args: Namespace) -> None:
    image_path = Path(args.input)
    if not image_path.is_file():
        parser.error(f"File {image_path} does not exist or is not a file")

    # Read message bytes
    if args.message_file is not None:
        message_file_path = Path(args.message_file)
        if not message_file_path.is_file():
            parser.error(f"File {message_file_path} does not exist or is not a file")
        message = message_file_path.read_bytes()
    else:
        message = args.message.encode("utf-8")

    # Load image
    try:
        channels, size, mode = load_image(str(image_path))
    except Exception:
        parser.error(f"File {image_path} is not a proper image")

    payload = build_payload(message)

    lsb = LSB(channels, payload)
    positions = generate_positions(lsb.calculate_capacity(), args.password)

    try:
        steg_channels = lsb.embed_bits(positions)
    except LSBError as e:
        parser.error(str(e))

    # Save image
    try:
        save_image(args.output, steg_channels, size, mode)
    except FileNotFoundError:
        parser.error(f"No such file or directory: {args.output}")


def reveal_cmd(parser: ArgumentParser, args: Namespace) -> None:
    image_path = Path(args.input)
    if not image_path.is_file():
        parser.error(f"File {image_path} does not exist or is not a file")

    # Load image
    try:
        channels, size, mode = load_image(str(image_path))
    except Exception:
        parser.error(f"File {image_path} is not a proper image")

    lsb = LSB(channels)

    # Same permutation for header and payload
    positions = generate_positions(lsb.calculate_capacity(), args.password)

    # 1) header bits
    header_positions = positions[: HEADER_SIZE * 8]
    try:
        total_payload_bits = lsb.extract_total_payload_bits_from_header(header_positions)
    except MagicError as e:
        parser.error(e.args[0])

    # 2) payload bits (header + message)
    payload_bits = lsb.extract_bits(total_payload_bits, positions)
    payload_bytes = bits_to_bytes(payload_bits)

    try:
        message = parse_payload(payload_bytes)
    except MagicError:
        parser.error("No hidden message found")

    # Output handling
    if args.output:
        try:
            Path(args.output).write_bytes(message)
        except OSError:
            parser.error(f"No such file or directory: {args.output}")
        print("The message was revealed!")
        print(f"Successfully saved {args.output}")
        return

    print("The message was revealed!")

    if args.raw:
        # Safe terminal output for arbitrary bytes:
        print(repr(message))
        return

    # Default: try to decode as UTF-8
    try:
        print(message.decode("utf-8"))
    except UnicodeDecodeError:
        # Fallback: show raw bytes representation
        print(repr(message))


def capacity_cmd(parser: ArgumentParser, args: Namespace) -> None:
    image_path = Path(args.input)
    if not image_path.is_file():
        parser.error(f"File {image_path} does not exist or is not a file")

    try:
        channels, size, mode = load_image(str(image_path))
    except Exception:
        parser.error(f"File {image_path} is not a proper image")

    lsb = LSB(channels)

    payload_capacity_bytes = lsb.calculate_capacity() // 8  # includes header
    message_capacity_bytes = max(0, payload_capacity_bytes - HEADER_SIZE)

    print(f"Capacity (payload total): {format_size(payload_capacity_bytes)}")
    print(f"Capacity (message only):  {format_size(message_capacity_bytes)}  (minus {HEADER_SIZE}B header)")


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "hide":
        hide_cmd(parser, args)
    elif args.command == "reveal":
        reveal_cmd(parser, args)
    elif args.command == "capacity":
        capacity_cmd(parser, args)


if __name__ == "__main__":
    main()