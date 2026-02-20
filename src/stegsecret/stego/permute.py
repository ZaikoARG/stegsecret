from __future__ import annotations

import hashlib
import random


def _password_to_seed(password: str) -> int:
    digest = hashlib.sha256(password.encode("utf-8")).digest()
    return int.from_bytes(digest, "big")


def generate_positions(size: int, password: str | None) -> list[int]:
    """
    Returns a list of indexes [0..size-1] in either sequential order (no password)
    or a deterministic pseudo-random order (with password).
    """
    positions = list(range(size))

    if password is None:
        return positions

    seed = _password_to_seed(password)
    rng = random.Random(seed)
    rng.shuffle(positions)
    return positions