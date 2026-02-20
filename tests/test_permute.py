from stegsecret.stego.permute import generate_positions


def test_generate_positions_no_password_is_sequential():
    assert generate_positions(10, None) == list(range(10))


def test_generate_positions_deterministic_for_same_password():
    p1 = generate_positions(100, "clave")
    p2 = generate_positions(100, "clave")
    assert p1 == p2


def test_generate_positions_changes_with_password():
    p1 = generate_positions(100, "a")
    p2 = generate_positions(100, "b")
    assert p1 != p2


def test_generate_positions_is_permutation():
    size = 200
    p = generate_positions(size, "clave")
    assert sorted(p) == list(range(size))