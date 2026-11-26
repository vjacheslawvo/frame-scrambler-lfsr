"""
Злам шифру перебором ключа (brute force) без знання оригіналу.

Ідея: ключ - це стан 16-бітного LFSR, тобто всього 65535 варіантів.
Для кожного кандидата "розшифровуємо" кадр і рахуємо, наскільки гладко
стикуються сусідні фрагменти (сума різниць пікселів на межах).
У правильного ключа межі майже непомітні - мінімальна "ціна".

Щоб не різати картинку 65535 разів, заздалегідь рахуємо матриці
H[a,b] - ціна, якщо фрагмент b стоїть праворуч від a,
V[a,b] - ціна, якщо фрагмент b стоїть під a.

  python attack.py out/frames/enc_05.png --grid 4x3
  python attack.py out/enc_12x10.png --grid 12x10
"""
import argparse
import time

import numpy as np
from PIL import Image

from scrambler import (crop_to_grid, decrypt, inverse_permutation,
                       make_permutation, split_blocks)


def edge_costs(blocks):
    n = len(blocks)
    b = [blk.astype(np.int32) for blk in blocks]
    H = np.zeros((n, n))
    V = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            H[i, j] = np.abs(b[i][:, -1] - b[j][:, 0]).mean()
            V[i, j] = np.abs(b[i][-1, :] - b[j][0, :]).mean()
    return H, V


def arrangement_cost(order, H, V, cols, rows):
    """order[pos] = індекс зашифрованого фрагмента, що стоїть на позиції pos."""
    cost = 0.0
    for r in range(rows):
        for c in range(cols):
            p = r * cols + c
            if c + 1 < cols:
                cost += H[order[p], order[p + 1]]
            if r + 1 < rows:
                cost += V[order[p], order[p + cols]]
    return cost


def brute_force(enc, cols, rows):
    enc = crop_to_grid(enc, cols, rows)
    H, V = edge_costs(split_blocks(enc, cols, rows))
    n = cols * rows
    best = []
    for seed in range(1, 1 << 16):
        perm = make_permutation(seed, n)
        # при дешифруванні на позицію i стає фрагмент inv[i] зашифрованого кадру
        order = inverse_permutation(perm)
        best.append((arrangement_cost(order, H, V, cols, rows), seed))
    best.sort()
    return best


def main():
    p = argparse.ArgumentParser()
    p.add_argument("input", help="зашифрований кадр")
    p.add_argument("--grid", default="4x3")
    p.add_argument("--out", default="out/cracked.png")
    a = p.parse_args()
    cols, rows = map(int, a.grid.lower().split("x"))

    enc = np.array(Image.open(a.input).convert("RGB"))
    t0 = time.time()
    best = brute_force(enc, cols, rows)
    dt = time.time() - t0

    print(f"Перебрано 65535 ключів за {dt:.1f} с")
    print("Топ-5 кандидатів (ціна межі, ключ):")
    for cost, seed in best[:5]:
        print(f"  {cost:10.1f}  {seed}")
    key = best[0][1]
    Image.fromarray(decrypt(enc, key, cols, rows)).save(a.out)
    print(f"Знайдений ключ: {key}, розшифрований кадр: {a.out}")


if __name__ == "__main__":
    main()
