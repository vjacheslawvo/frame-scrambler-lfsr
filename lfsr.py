"""
16-бітний регістр зсуву з лінійним зворотним зв'язком (LFSR, схема Фібоначчі).

Поліном x^16 + x^14 + x^13 + x^11 + 1 - примітивний, тому період
максимальний: 2^16 - 1 = 65535 станів. Початковий стан (seed) і є ключем.
"""


class LFSR16:
    TAPS = (16, 14, 13, 11)  # відводи зворотного зв'язку
    MASK = 0xFFFF

    def __init__(self, seed: int):
        seed &= self.MASK
        if seed == 0:
            # нульовий стан для LFSR "мертвий" - він ніколи з нього не вийде
            raise ValueError("seed не може бути 0 (по модулю 2^16)")
        self.state = seed

    def next_bit(self) -> int:
        s = self.state
        bit = 0
        for t in self.TAPS:
            bit ^= (s >> (16 - t)) & 1
        self.state = ((s >> 1) | (bit << 15)) & self.MASK
        return bit

    def next_bits(self, n: int) -> int:
        """Збирає n послідовних бітів у ціле число."""
        value = 0
        for _ in range(n):
            value = (value << 1) | self.next_bit()
        return value

    def randbelow(self, n: int) -> int:
        """Рівномірне число з [0, n) - відкидаємо значення, які не влазять (rejection sampling)."""
        if n <= 1:
            return 0
        k = (n - 1).bit_length()
        while True:
            r = self.next_bits(k)
            if r < n:
                return r


if __name__ == "__main__":
    # швидка перевірка періоду
    g = LFSR16(0xACE1)
    start = g.state
    period = 0
    while True:
        g.next_bit()
        period += 1
        if g.state == start:
            break
    print("Період LFSR:", period)
