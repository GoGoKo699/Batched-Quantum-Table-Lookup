"""Exact bit-table circuits. Run directly for small gate counts.

All lists use low degree or low bit first. A gate is a tuple consisting of its
name, controls and destination. Addresses precede targets, followed by scratch.
The two negative bit labels are compiler constants, never physical wires.
This deliberately retains arithmetic history to make uncomputation inspectable.
"""
from collections import Counter
from itertools import groupby, zip_longest
from math import isqrt

ZERO, ONE = -2, -1


class Circuit:
    def __init__(self, data_wires):
        self.width = self.data = self._next = data_wires
        self.gates = []

    def fresh(self):
        self._next += 1
        self.width = max(self.width, self._next)
        return self._next - 1

    def toggle(self, src, dst):
        if src == ONE:
            self.gates.append(("X", dst))
        elif src != ZERO:
            self.gates.append(("CX", src, dst))

    def xor(self, a, b):
        if a == b:
            return ZERO
        if ZERO in (a, b):
            return max(a, b)
        out = self.fresh()
        self.toggle(a, out)
        self.toggle(b, out)
        return out

    def conjunction(self, a, b):
        if ZERO in (a, b):
            return ZERO
        if a == b or a == ONE:
            return b
        if b == ONE:
            return a
        out = self.fresh()
        self.gates.append(("CCX", a, b, out))
        return out

    def mark(self):
        return len(self.gates), self._next

    def unwind(self, mark, end):
        """Undo gates from the mark to end, retaining any intervening copies."""
        start, width = mark
        self.gates.extend(reversed(self.gates[start:end]))
        self._next = width

    def run(self, inputs, ones=1):
        """Basis simulation. Integers can pack many trials, one per bit."""
        if len(inputs) != self.data:
            raise ValueError("wrong number of data wires")
        bits = list(inputs) + [0] * (self.width - self.data)
        for g in self.gates:
            if g[0] == "X":
                bits[g[1]] ^= ones
            elif g[0] == "CX":
                bits[g[2]] ^= bits[g[1]]
            else:
                bits[g[3]] ^= bits[g[1]] & bits[g[2]]
        return bits


def binary_field(minimum):
    """Choose a degree w >= minimum and an irreducible binary modulus.

    For d a power of three, z^(2d) + z^d + 1 has primitive (3d)-th
    roots. Each has degree ord_(3d)(2) = 2d. Indeed the exponent of 3
    dividing 4^d - 1 starts at one and increases by one per cubing.
    Degree four also has the small irreducible z^4 + z + 1.
    """
    if minimum in (3, 4):
        return 4, 0b10011
    d = 1
    while 2*d < minimum:
        d *= 3
    return 2*d, (1 << (2*d)) | (1 << d) | 1


class Arithmetic:
    def __init__(self, circuit, minimum):
        self.c = circuit
        self.w, self.modulus = binary_field(minimum)
        self.zero, self.one = self.constant(0), self.constant(1)
        self.vanishing = {1: {1: self.one}}
        self.splits = {}

    def constant(self, x):
        return tuple(ONE if x >> i & 1 else ZERO for i in range(self.w))

    def add(self, a, b):
        return tuple(self.c.xor(x, y) for x, y in zip(a, b))

    def mul(self, a, b):
        """A public operand makes every partial product a wire or a constant."""
        buf = [ZERO] * (2 * self.w - 1)
        for i, x in enumerate(a):
            for j, y in enumerate(b):
                bit = self.c.conjunction(x, y)
                buf[i+j] = self.c.xor(buf[i+j], bit)
        for i in reversed(range(self.w - 1)):
            for j in range(self.w):
                if self.modulus >> j & 1:
                    buf[i+j] = self.c.xor(buf[i+j], buf[i+self.w])
        return tuple(buf[:self.w])

    def split(self, d, start):
        """Fixed data for two cosets of the first d field elements.

        L_d vanishes on [0,d). The two child moduli are L_d+c0 and L_d+c1.
        Their sum is the nonzero constant L_d(d). The parent at start 0 has
        polynomial L_(2d) = L_d^2 + L_d(d) L_d. All d here are powers of two.
        """
        if (d, start) in self.splits:
            return self.splits[d, start]
        if d not in self.vanishing:
            self.split(d // 2, 0)
        terms = self.vanishing[d]

        def value(x):
            y, z = self.zero, self.constant(x)
            for i in range(d.bit_length()):
                y = self.add(y, self.mul(terms[1 << i], z))
                z = self.mul(z, z)
            return y

        c0, delta = value(start), value(d)
        c1 = self.add(c0, delta)
        if 2*d not in self.vanishing:
            parent = {2*j: self.mul(v, v) for j, v in terms.items()}
            for j, v in terms.items():
                parent[j] = self.add(parent.get(j, self.zero), self.mul(delta, v))
            self.vanishing[2*d] = parent
        inverse = self.one
        for _ in range(self.w - 1):
            inverse = self.mul(inverse, delta)
            inverse = self.mul(inverse, inverse)
        assert self.mul(inverse, delta) == self.one
        low = [(j, v) for j, v in terms.items() if j < d]
        self.splits[d, start] = low, c0, c1, inverse
        return self.splits[d, start]

    def evaluate(self, a, start=0):
        """Additive transform on len(a) public points, a power of two."""
        if len(a) == 1:
            return a
        d = len(a) // 2
        low, c0, c1, _ = self.split(d, start)
        buf = a[:]
        # Divide by L_d in place. The high half holds the quotient.
        for i in reversed(range(d)):
            for j, v in low:
                buf[i+j] = self.add(buf[i+j], self.mul(v, buf[i+d]))

        def child(c):
            return [self.add(x, self.mul(c, y)) for x, y in zip(buf[:d], buf[d:])]

        return self.evaluate(child(c0), start) + self.evaluate(child(c1), start+d)

    def interpolate(self, values, start=0):
        if len(values) == 1:
            return values
        d = len(values) // 2
        low, c0, _, inv = self.split(d, start)
        left = self.interpolate(values[:d], start)
        right = self.interpolate(values[d:], start+d)
        out = left + [self.zero]*d
        for i, (x, y) in enumerate(zip(left, right)):
            q = self.mul(inv, self.add(x, y))
            for j, v in low + [(0, c0), (d, self.one)]:
                out[i+j] = self.add(out[i+j], self.mul(v, q))
        return out

    def plus(self, a, b):
        return [self.add(x, y) for x, y in zip_longest(a, b, fillvalue=self.zero)]

    def product(self, a, b):
        size = len(a) + len(b) - 1
        count = 1 << (size - 1).bit_length()
        assert count <= 1 << self.w

        def transform(v):
            return self.evaluate(v + [self.zero]*(count - len(v)))

        values = [self.mul(x, y) for x, y in zip(transform(a), transform(b))]
        return self.interpolate(values)[:size]

    def remainder(self, a, monic):
        """Reversed monic divisor has constant coefficient one."""
        d = len(monic) - 1
        m = len(a) - d
        if m <= 0:
            return a
        rev = monic[::-1]
        inv = [self.one]
        while len(inv) < m:
            size = min(2 * len(inv), m)
            # Newton doubling in characteristic two gives inv' = rev * inv^2.
            square = self.product(inv, inv)
            inv = self.product(rev[:size], square)[:size]
        q = self.product(a[::-1][:m], inv)[:m][::-1]
        return self.plus(a[:d], self.product(q, monic)[:d])

    def tree(self, xs):
        if len(xs) == 1:
            return [xs[0], self.one], None, None
        mid = len(xs) // 2
        left, right = self.tree(xs[:mid]), self.tree(xs[mid:])
        return self.product(left[0], right[0]), left, right

    def descend(self, node, residue):
        _, left, right = node
        if left is None:
            return [residue[0]]
        return [v for child in (left, right)
                for v in self.descend(child, self.remainder(residue, child[0]))]

    def combine(self, f, k, j, powers):
        """Accumulate one block row without reducing any single term."""
        r = len(powers) - 1
        dest = [tuple(self.c.fresh() for _ in range(self.w)) for _ in range(2*k-1)]
        for i in range(r):
            base = k * (i + j*r)
            block = f[base:base+k]
            if not block:
                break
            mark = self.c.mark()
            term = self.product(block, powers[i])
            end = len(self.c.gates)
            for word, target in zip(term, dest):
                for src, dst in zip(word, target):
                    self.c.toggle(src, dst)
            self.c.unwind(mark, end)
        return dest

    def batch(self, f, xs):
        k = len(xs)
        r = isqrt((len(f)-1) // k) + 1
        root = self.tree(xs)
        powers = [[self.one]]
        for _ in range(r):
            powers.append(self.remainder([self.zero]*k + powers[-1], root[0]))
        residue = [self.zero]
        for j in reversed(range(r)):
            row = self.combine(f, k, j, powers)
            step = self.plus(row, self.product(residue, powers[r]))
            residue = self.remainder(step, root[0])
        return self.descend(root, residue)


def compile_lookup(n, k, support, *, sparse=False):
    """Compile k copies of f, with f(x)=1 exactly for x in support."""
    support = [key for key, _ in groupby(sorted(support))]
    if n < 1 or not 1 <= k <= 1 << n or any(not 0 <= x < 1 << n for x in support):
        raise ValueError("require n >= 1, 1 <= k <= 2**n and n-bit support keys")
    c = Circuit(n*k+k)
    if not support:
        return c
    field = Arithmetic(c, n+1)
    if sparse:
        f = field.tree([field.constant(x) for x in support])[0]
    else:
        table = [field.zero] * (1 << n)
        for x in support:
            table[x] = field.one
        f = field.interpolate(table)
    xs = [tuple(range(n*i, n*(i+1))) + (ZERO,)*(field.w-n) for i in range(k)]
    values = field.batch(f, xs)
    outputs = []
    for word in values:
        if sparse:
            flag = ONE
            for bit in word:
                flag = c.conjunction(flag, c.xor(bit, ONE))
            outputs.append(flag)
        else:
            outputs.append(word[0])
    end = len(c.gates)
    for j, bit in enumerate(outputs):
        c.toggle(bit, n*k+j)
    c.gates.extend(reversed(c.gates[:end]))
    return c


if __name__ == "__main__":
    for mode in (False, True):
        circuit = compile_lookup(3, 3, [1, 4, 6], sparse=mode)
        print("support roots" if mode else "dense interpolation")
        print("clean scratch", circuit.width - circuit.data)
        print(dict(Counter(g[0] for g in circuit.gates)))
