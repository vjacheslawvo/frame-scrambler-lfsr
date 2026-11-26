"""
Шифр перемішування фрагментів кадру (за статтею Mardiyanto et al., ISITIA 2021).

Алгоритм:
 1. Із ключа (seed) LFSR генерує таблицю перестановки на N = cols*rows елементів.
 2. Кадр ділиться на сітку cols x rows однакових фрагментів (у статті 4x3 = 12).
 3. Фрагменти переставляються згідно з таблицею і склеюються назад.
Дешифрування - та сама таблиця (той самий ключ), але обернена перестановка.
"""
import numpy as np

from lfsr import LFSR16


def make_permutation(seed: int, n: int) -> list[int]:
    """Таблиця перестановки: тасування Фішера-Єйтса, випадковість бере з LFSR."""
    gen = LFSR16(seed)
    perm = list(range(n))
    for i in range(n - 1, 0, -1):
        j = gen.randbelow(i + 1)
        perm[i], perm[j] = perm[j], perm[i]
    return perm


def inverse_permutation(perm: list[int]) -> list[int]:
    inv = [0] * len(perm)
    for i, p in enumerate(perm):
        inv[p] = i
    return inv


def crop_to_grid(img: np.ndarray, cols: int, rows: int) -> np.ndarray:
    """Обрізаємо кадр, щоб він ділився на сітку без залишку."""
    h, w = img.shape[:2]
    return img[: h - h % rows, : w - w % cols]


def split_blocks(img: np.ndarray, cols: int, rows: int) -> list[np.ndarray]:
    h, w = img.shape[:2]
    bh, bw = h // rows, w // cols
    return [img[r * bh:(r + 1) * bh, c * bw:(c + 1) * bw]
            for r in range(rows) for c in range(cols)]


def merge_blocks(blocks: list[np.ndarray], cols: int, rows: int) -> np.ndarray:
    return np.vstack([np.hstack(blocks[r * cols:(r + 1) * cols]) for r in range(rows)])


def apply_permutation(img: np.ndarray, perm: list[int], cols: int, rows: int) -> np.ndarray:
    """На позицію i ставимо фрагмент perm[i]."""
    blocks = split_blocks(img, cols, rows)
    return merge_blocks([blocks[p] for p in perm], cols, rows)


def encrypt(img: np.ndarray, seed: int, cols: int = 4, rows: int = 3) -> np.ndarray:
    img = crop_to_grid(img, cols, rows)
    perm = make_permutation(seed, cols * rows)
    return apply_permutation(img, perm, cols, rows)


def decrypt(img: np.ndarray, seed: int, cols: int = 4, rows: int = 3) -> np.ndarray:
    img = crop_to_grid(img, cols, rows)
    perm = make_permutation(seed, cols * rows)
    return apply_permutation(img, inverse_permutation(perm), cols, rows)


def correlation(a: np.ndarray, b: np.ndarray) -> float:
    """Коефіцієнт кореляції Пірсона між двома кадрами (як у таблицях статті)."""
    a = a.astype(np.float64).ravel()
    b = b.astype(np.float64).ravel()
    return float(np.corrcoef(a, b)[0, 1])
