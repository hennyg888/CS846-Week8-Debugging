import os
import numpy as np
import zlib
import time

from loop import process_bytes

def main():
    start_time = time.perf_counter()
    input_path = "Frankenstein.txt"
    iters = 100

    #input preparation
    if not os.path.isfile(input_path):
        print(f"input file does not exist: {input_path}")
        return

    data = open(input_path, "rb").read()

    def cosine_similarity(v1, v2):
        import math
        dot = sum(a * b for a, b in zip(v1, v2))
        mag1 = math.sqrt(sum(a * a for a in v1))
        mag2 = math.sqrt(sum(b * b for b in v2))
        return dot / (mag1 * mag2) if mag1 and mag2 else 0

    try:
        with open(input_path, "r", encoding="utf-8", errors="ignore") as tf:
            lines = [tf.readline() for _ in range(5)]
    except Exception:
        lines = []
    text = "".join(lines).lower()

    try:
        with open(input_path, "r", encoding="utf-8", errors="ignore") as tf:
            all_lines = tf.readlines()
            last_lines = all_lines[-5:]
    except Exception:
        last_lines = []

    flat = "".join(last_lines).encode("utf-8")
    n = max(1, len(flat) // 5)
    operand = np.frombuffer(flat, dtype=np.uint8).astype(np.float64)
    operand = np.resize(operand, (n, n))

    freq = [text.count(chr(ord("a") + i)) for i in range(26)]

    ref = [1] * 26
    sim = cosine_similarity(freq, ref)

    iters = int(100 + sim * 100)
    iters = max(100, min(200, iters))

    #main loop
    out = bytearray()
    for idx in range(0, len(data), 3):
        chunk = data[idx : idx + 3]
        digest = process_bytes(chunk, operand, n, iters)
        out.extend(digest)
    enc = bytes(out)

    #output write
    txt_path = "result.bin"
    try:
        compressed = zlib.compress(enc, level=9)
        with open(txt_path, "wb") as bf:
            bf.write(compressed)
    except Exception as e:
        print(f"Failed to write output: {e}")
    
    end_time = time.perf_counter()
    print(f"Done. Elapsed time: {end_time - start_time:.2f} seconds")

if __name__ == "__main__":
    main()
