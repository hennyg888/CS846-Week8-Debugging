import numpy as np


def process_bytes(bs, operand, n, iters):
    out = bytearray()
    for b in bs:
        vec = np.fromiter(
            ((float((b * (i + iters // 10)) % 257) / 257.0) for i in range(n)),
            dtype=np.float64,
        )
        mat = operand.dot(vec)
        out.extend(mat.tobytes() + bytes((b,)))
    return bytes(out)
