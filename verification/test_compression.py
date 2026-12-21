"""Small amplitude checks for Pauli compression and unnormalized leaf weights.

A signed Pauli is (sign, X mask, Z mask). The two low input bits are the
address. Each path instruction pairs a Pauli with None for a rotation or
with the required binary outcome for a projector.
"""
from math import cos, pi, sin, sqrt
from random import Random
import unittest


def parity_sign(bits):
    return -1 if bits.bit_count() % 2 else 1


def apply(state, pauli):
    sign, x, z = pauli
    phase = sign * 1j ** (x & z).bit_count()
    out = [0j] * len(state)
    for i, amp in enumerate(state):
        out[i ^ x] = phase * parity_sign(z & i) * amp
    return out


def probability(state, path):
    """Leave projections unnormalized to retain the probability of reaching a leaf."""
    for pauli, bit in path:
        image = apply(state, pauli)
        if bit is None:
            a, b = cos(pi / 8), -1j * sin(pi / 8)
        else:
            a, b = 0.5, (-1) ** bit / 2
        state = [a * v + b * w for v, w in zip(state, image)]
    return sum(abs(v) ** 2 for v in state)


def encode(state, path):
    """Prepare W|state> with the new register low and the old register inert."""
    m = len(path)
    size = 1 << m
    encoded = [0j] * (size * len(state))
    for u in range(size):
        block = state
        # Ascending execution gives the adjoint of the ordered product.
        for j, (pauli, _) in enumerate(path):
            if (u >> j) & 1:
                block = apply(block, pauli)
        for i, amp in enumerate(block):
            encoded[i * size + u] = amp / sqrt(size)

    instructions = []
    for j, ((_, x, z), bit) in enumerate(path):
        mask = 0
        for k, ((_, xk, zk), _) in enumerate(path[:j]):
            if parity_sign((x & zk) ^ (z & xk)) == -1:
                mask |= 1 << k
        instructions.append((z & 3, mask, bit))
    return encoded, instructions


def decode(encoded, instructions, address):
    path = []
    for j, (address_mask, mask, bit) in enumerate(instructions):
        sign = parity_sign(address_mask & address)
        path.append(((sign, 1 << j, mask), bit))
    return probability(encoded, path)


class CompressionTest(unittest.TestCase):
    def check_path(self, path):
        # One advice qubit in (|0> + (1+i)|1>)/sqrt(3).
        zero = [1 / sqrt(3), 0, 0, 0, (1 + 1j) / sqrt(3), 0, 0, 0]
        encoded, instructions = encode(zero, path)
        weights = []
        for address in range(4):
            translated = [zero[i ^ address] for i in range(8)]
            expected = probability(translated, path)
            actual = decode(encoded, instructions, address)
            self.assertAlmostEqual(expected, actual, places=12)
            weights.append(actual)
        return weights

    def test_signed_rotations(self):
        rng = Random(721)
        for _ in range(32):
            axes = [(rng.choice([-1, 1]), rng.randrange(8), rng.randrange(8))
                    for _ in range(4)]
            # Include repeated generators and a signed identity.
            path = [(p, None) for p in axes + [axes[0], (-1, 0, 0)]]
            self.check_path(path + [(axes[1], 1)])

    def test_adaptive_leaves(self):
        # The first outcome chooses both the rotation and the score observable.
        rotations = [(1, 4, 3), (-1, 2, 1)]
        scores = [(-1, 1, 4), (1, 0, 2)]
        totals = [0.0] * 4
        for bit in (0, 1):
            prefix = [((1, 1, 2), None), ((1, 5, 1), bit)]
            reached = self.check_path(prefix)
            self.assertTrue(all(0 < p < 1 for p in reached))
            branches = []
            for answer in (0, 1):
                path = prefix + [(rotations[bit], None), (scores[bit], answer)]
                branches.append(self.check_path(path))
            for x in range(4):
                joint_sum = branches[0][x] + branches[1][x]
                self.assertAlmostEqual(joint_sum, reached[x], places=12)
                totals[x] += joint_sum
        for total in totals:
            self.assertAlmostEqual(total, 1.0, places=12)


if __name__ == "__main__":
    unittest.main()
