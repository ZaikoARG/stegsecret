from PIL import Image

def load_image(image_path: str) -> tuple[list[int], tuple[int, int], str]:
    img = Image.open(image_path)

    if img.mode not in ("RGB", "RGBA"):
        img = img.convert("RGBA")

    mode = img.mode
    size = img.size  # (width, height)
    channels = list(img.tobytes())
    return channels, size, mode


def save_image(image_path: str, channels: list[int], size: tuple[int, int], mode: str) -> None:
    img = Image.frombytes(mode, size, bytes(channels))
    img.save(image_path)