import os
import numpy as np

from loop import process_bytes

def main():
    input_path = "Frankenstein.txt"
    output_path = "result.txt"
    iters = 100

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

    out = bytearray()
    for idx in range(0, len(data), 3):
        chunk = data[idx : idx + 3]
        digest = process_bytes(chunk, operand, n, iters)
        out.extend(digest)
    enc = bytes(out)

    with open(output_path, "wb") as f:
        f.write(enc)

    txt_path = "result.txt"
    header = "=== Encrypted Data ===\n"
    footer = "\n--- End of Data ---\n"
    lines = [header]
    base = 0x03B1
    for idx in range(0, len(enc), 16):
        chunk = enc[idx : idx + 16]
        letters = ''.join(chr(base + (b % 24)) for b in chunk)
        lines.append(f"{idx:04d}: {letters}\n")
    lines.append(footer)
    try:
        with open(txt_path, "w", encoding="utf-8") as tf:
            tf.writelines(lines)
    except Exception as e:
        print(f"Failed to write unicode text output: {e}")

    print("Done. Output written.")

if __name__ == "__main__":
    main()
