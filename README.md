# stegsecret — Tiny LSB Steganography CLI
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Pillow](https://img.shields.io/badge/Pillow-Image%20I%2FO-8A2BE2)
![Pytest](https://img.shields.io/badge/Tests-pytest-0A9EDC?logo=pytest&logoColor=white)
![CLI](https://img.shields.io/badge/Interface-CLI-4B5563)
![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)

`stegsecret` is a small command-line tool written in Python that hides and reveals messages inside images using a classic **LSB (Least Significant Bit)** technique.

This project was built purely for **personal enjoyment and learning**.  
It is **not** a professional-grade steganography implementation, and it is not intended to provide strong security. Think of it as an educational/experimental project to better understand how bit-level embedding works.

## Features

- Hide a message string (UTF-8) into an image
- Hide a binary file into an image
- Reveal the hidden payload from an image
- Optional password-based deterministic permutation of embedding positions
- Works with both **RGB** and **RGBA** images (mode is preserved)

## How It Works (High-Level)

1. A payload is built with a simple header:
   - `MAGIC` (4 bytes): `STEG`
   - `LEN` (4 bytes): payload length in bytes (big-endian)
   - `DATA` (N bytes): the actual message/file bytes
2. Payload bytes are converted to bits.
3. Each bit is embedded into the **least significant bit** of an image channel value (R/G/B[/A]).
4. If a password is provided, embedding/extraction uses a deterministic shuffled order of channel indices.

### Important Notes / Limitations

- **PNG is recommended.** Lossy formats (like JPG) will usually destroy embedded data.
- Any operation that changes pixel data (re-encoding, resizing, filtering, aggressive optimization) may corrupt the hidden message.
- The “password” feature provides **obfuscation**, not cryptographic security.

## Installation

Clone the repository and install in editable mode:

```bash
pip install -e ".[dev]"
```

This installs the CLI command and test dependencies (pytest).

## Usage

### Hide a text message

```bash
stegsecret hide -i input.png -o output.png -m "hello world"
```

With a password:

```bash
stegsecret hide -i input.png -o output.png -m "hello world" -p mypassword
```

### Hide a file (binary-safe)

```bash
stegsecret hide -i input.png -o output.png -mf secret.bin
```

### Reveal a message

```bash
stegsecret reveal -i output.png
```

With password:

```bash
stegsecret reveal -i output.png -p mypassword
```

### Reveal to a file

```bash
stegsecret reveal -i output.png -o revealed.bin
```

### Raw output (do not UTF-8 decode)

```bash
stegsecret reveal -i output.png --raw
```

### Check capacity

```bash
stegsecret capacity -i input.png
```

The tool reports:

* total payload capacity
* message-only capacity (payload minus header)

## Running Tests

```bash
pytest
```

## Project Structure

```text
src/stegsecret/
  cli.py            # command-line interface
  stego/
    codec.py        # header + bytes<->bits conversions
    lsb.py          # LSB embedding/extraction
    permute.py      # deterministic shuffling using a password
    errors.py       # custom exceptions
  io/
    image.py        # load/save images, preserve RGB/RGBA
tests/              # pytest suite
```

## Disclaimer

This is a hobby/learning project.
If you need secure steganography or cryptographic confidentiality, do not rely on this code—use well-reviewed tools and audited libraries.

## License

This project is licensed under the **MIT License**. See the `LICENSE` file for details.

## Author

Created by **Luciano Federico Pereira (ZaikoARG)**.
