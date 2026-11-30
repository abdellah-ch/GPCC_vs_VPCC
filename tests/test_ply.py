import numpy as np
import pytest

from ecopcc.datasets.ply import PlyError, PointCloud, canonical_digest, count_points, read_ply, write_ply


def cloud(n=50, seed=0):
    r = np.random.default_rng(seed)
    return PointCloud(r.integers(0, 1023, (n, 3)).astype(float), r.integers(0, 255, (n, 3)).astype(np.uint8))


@pytest.mark.parametrize("binary", [True, False])
def test_roundtrip(tmp_path, binary):
    pc = cloud()
    p = str(tmp_path / "a.ply")
    write_ply(p, pc, binary=binary)
    q = read_ply(p)
    assert count_points(p) == len(pc)
    assert np.allclose(q.xyz, pc.xyz) and (q.rgb == pc.rgb).all()
    assert canonical_digest(q) == canonical_digest(pc)


def test_colour_read_by_name_not_position(tmp_path):
    """TMC13 writes green, blue, red: the reader must not swap channels."""
    p = tmp_path / "gbr.ply"
    p.write_text("ply\nformat ascii 1.0\nelement vertex 1\nproperty double x\nproperty double y\nproperty double z\n"
                 "property uchar green\nproperty uchar blue\nproperty uchar red\nend_header\n1 2 3 10 20 30\n")
    q = read_ply(str(p))
    assert tuple(q.rgb[0]) == (30, 10, 20)   # (r, g, b)


def test_big_endian_and_extra_props(tmp_path):
    import struct
    p = tmp_path / "be.ply"
    hdr = ("ply\nformat binary_big_endian 1.0\nelement vertex 2\nproperty float x\nproperty float y\nproperty float z\n"
           "property uchar red\nproperty uchar green\nproperty uchar blue\nproperty float quality\nend_header\n")
    body = b"".join(struct.pack(">fffBBBf", i, i + 1, i + 2, 1, 2, 3, 0.5) for i in range(2))
    p.write_bytes(hdr.encode() + body)
    q = read_ply(str(p))
    assert q.xyz.tolist() == [[0, 1, 2], [1, 2, 3]] and q.rgb.tolist() == [[1, 2, 3]] * 2


def test_not_a_ply(tmp_path):
    p = tmp_path / "x.ply"
    p.write_text("hello")
    with pytest.raises(PlyError):
        read_ply(str(p))


def test_digest_is_order_independent():
    pc = cloud()
    perm = np.random.default_rng(1).permutation(len(pc))
    assert canonical_digest(pc) == canonical_digest(PointCloud(pc.xyz[perm], pc.rgb[perm]))
