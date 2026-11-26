"""
Консольна утиліта: шифрування / дешифрування одного зображення.

  python main.py encrypt images/astronaut.png out/enc.png --key 44257 --grid 4x3
  python main.py decrypt out/enc.png out/dec.png --key 44257 --grid 4x3
"""
import argparse

import numpy as np
from PIL import Image

from scrambler import correlation, crop_to_grid, decrypt, encrypt


def parse_grid(s: str) -> tuple[int, int]:
    cols, rows = s.lower().split("x")
    return int(cols), int(rows)


def main():
    p = argparse.ArgumentParser(description="Шифр перемішування фрагментів кадру (LFSR)")
    p.add_argument("mode", choices=["encrypt", "decrypt"])
    p.add_argument("input")
    p.add_argument("output")
    p.add_argument("--key", type=int, default=44257, help="seed LFSR, 1..65535")
    p.add_argument("--grid", default="4x3", help="сітка СТОВПЦІxРЯДКИ, напр. 4x3 або 12x10")
    a = p.parse_args()

    cols, rows = parse_grid(a.grid)
    img = np.array(Image.open(a.input).convert("RGB"))
    fn = encrypt if a.mode == "encrypt" else decrypt
    out = fn(img, a.key, cols, rows)
    Image.fromarray(out).save(a.output)

    r = correlation(crop_to_grid(img, cols, rows), out)
    print(f"{a.mode}: {a.input} -> {a.output}, ключ={a.key}, сітка={cols}x{rows}")
    print(f"кореляція вхід/вихід: {r:.4f} (схожість {abs(r) * 100:.2f}%)")


if __name__ == "__main__":
    main()
