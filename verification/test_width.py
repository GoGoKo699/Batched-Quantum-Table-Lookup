"""Independent GF(8) check of the two-register schedule, using long division."""
from itertools import product, zip_longest
import unittest


def mul(a, b):
    value = 0
    while b:
        if b & 1:
            value ^= a
        b >>= 1
        a <<= 1
        if a & 8:
            a ^= 0b1011  # t^3 + t + 1
    return value


def plus(a, b):
    return [x ^ y for x, y in zip_longest(a, b, fillvalue=0)]


def times(a, b):
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i+j] ^= mul(x, y)
    return out


def roots(keys):
    polynomial = [1]
    for x in keys:
        polynomial = times(polynomial, [x, 1])
    return polynomial


def rem(a, q):
    out = a[:]
    while len(out) >= len(q):
        lead = out.pop()
        offset = len(out) + 1 - len(q)
        for i, coefficient in enumerate(q[:-1]):
            out[offset+i] ^= mul(lead, coefficient)
    return out + [0] * (len(q)-1-len(out))


class WidthTest(unittest.TestCase):
    def test_two_registers(self):
        # Translate all four keys by the high bit, including original zero.
        keys = range(4, 8)
        for k in range(1, 5):
            for xs in product(keys, repeat=k):
                q = roots(xs)
                self.assertNotEqual(q[0], 0)
                scalar = next(a for a in range(1, 8) if mul(q[0], a) == 1)
                z_inv = [mul(x, scalar) for x in q[1:]]
                for mask in range(16):
                    support = {x for x in keys if mask >> (x-4) & 1}
                    f = roots(support)
                    for b in range(1, (len(f)-1)//k + 2):
                        stride = k*b
                        step = rem([0]*stride + [1], q)
                        inv = [1]
                        for _ in range(stride):
                            inv = rem(times(inv, z_inv), q)
                        self.assertEqual(rem(times(step, inv), q), [1] + [0]*(k-1))
                        h, spare = [0]*k, [0]*k
                        for start in reversed(range(0, len(f), stride)):
                            row = [0]
                            for i in range(b):
                                block = f[start+i*k:start+(i+1)*k]
                                power = rem([0]*(i*k) + [1], q)
                                row = plus(row, times(block or [0], power))
                            spare = plus(spare, rem(plus(times(step, h), row), q))
                            old = rem(times(inv, rem(plus(spare, row), q)), q)
                            h = plus(h, old)
                            self.assertEqual(h, [0]*k)
                            h, spare = spare, h
                        self.assertEqual(h, rem(f, q))
                        for x in xs:
                            self.assertEqual(rem(h, [x, 1]) == [0], x in support)

    def test_seven_t_phase(self):
        for x, y, z in product((0, 1), repeat=3):
            phase = x+y+z - (x^y) - (x^z) - (y^z) + (x^y^z)
            self.assertEqual(phase, 4*x*y*z)


if __name__ == "__main__":
    unittest.main()
