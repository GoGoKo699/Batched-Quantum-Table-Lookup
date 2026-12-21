"""Basis checks for the exact gate list, including scratch and arbitrary targets."""
from itertools import product
from random import Random
import unittest

from batch_circuit import Arithmetic, Circuit, compile_lookup


def pack(rows):
    """One integer per wire, with one bit per test input."""
    return [sum(b << j for j, b in enumerate(col)) for col in zip(*rows)]


def bits(x, n):
    return tuple((x >> i) & 1 for i in range(n))


class LookupTest(unittest.TestCase):
    def check_batch(self, n, k, support, inputs):
        expected = []
        for row in inputs:
            out = list(row)
            for j in range(k):
                x = sum(row[n*j+b] << b for b in range(n))
                out[n*k+j] ^= int(x in support)
            expected.append(out)
        xs, ys = pack(inputs), pack(expected)
        mask = (1 << len(inputs)) - 1
        for sparse in (False, True):
            with self.subTest(n=n, k=k, support=support, sparse=sparse):
                c = compile_lookup(n, k, support, sparse=sparse)
                self.assertTrue(all(
                    {"X": 2, "CX": 3, "CCX": 4}[g[0]] == len(g)
                    and len(set(g[1:])) == len(g)-1
                    and min(g[1:]) >= 0 and max(g[1:]) < c.width for g in c.gates))
                result = c.run(xs, ones=mask)
                self.assertEqual(result[:c.data], ys)
                self.assertFalse(any(result[c.data:]))

    def test_exhaustive(self):
        for n in (1, 2):
            for k in range(1, (1 << n) + 1):
                inputs = list(product((0, 1), repeat=(n+1)*k))
                for f in range(1 << (1 << n)):
                    support = [x for x in range(1 << n) if f >> x & 1]
                    self.check_batch(n, k, support, inputs)

    def test_larger_and_repeated(self):
        rng = Random(240)
        for n, k in [(3, 3), (3, 8), (4, 1), (4, 3), (4, 5)]:
            support = rng.sample(range(1 << n), (1 << (n-1)) + 1)
            inputs = [bits(x, n)*k + bits(0, k) for x in range(1 << n)]
            inputs += [bits(rng.getrandbits((n+1)*k), (n+1)*k) for _ in range(128)]
            self.check_batch(n, k, support, inputs)

    def test_fixed_convolution_is_linear(self):
        c = Circuit(16)
        arithmetic = Arithmetic(c, 4)
        variable = [tuple(range(j, j+4)) for j in range(0, 16, 4)]
        fixed = [arithmetic.constant(x) for x in (2, 7, 9, 10)]
        arithmetic.product(variable, fixed)
        self.assertTrue(any(g[0] == "CX" for g in c.gates))
        self.assertFalse(any(g[0] == "CCX" for g in c.gates))


if __name__ == "__main__":
    unittest.main()
