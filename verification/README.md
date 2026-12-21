# Reproduce the circuits and checks

Use Python 3.10 or newer with the standard library. Run from the repository root. The tests use deterministic inputs or fixed random seeds.

```sh
python3 verification/batch_circuit.py
python3 -m unittest discover -s verification -v
```

Expect seven tests and a final `OK`. The example has three 3-bit addresses and support {1, 4, 6}. The first command prints the following counts, including reversal.

| Method | Clean scratch | X | CX | CCX |
|---|---:|---:|---:|---:|
| Dense interpolation | 6,073 | 58 | 22,499 | 2,480 |
| Support roots | 6,094 | 82 | 19,827 | 2,498 |

One CCX uses seven T or inverse T gates under the [exact phase decomposition](../science/arithmetic.md#exact-reversible-gates). The example deliberately keeps arithmetic history. Its large constants make it useful for tracing gates, with no claim of a practical improvement at this size.

## Try repeated addresses

From the root, run this Python example. The four address bits encode two copies of 1, low bit first. The targets start at 0 and 1.

```python
from verification.batch_circuit import compile_lookup

c = compile_lookup(2, 2, [1], sparse=True)
out = c.run([1, 0, 1, 0, 0, 1])
assert out[:c.data] == [1, 0, 1, 0, 1, 0]
assert not any(out[c.data:])
```

[The compiler](batch_circuit.py) emits a list of X, CX and CCX tuples, with destination last. Its two negative labels denote compiler constants and never appear as gate operands. Select `sparse=False` to use interpolation. Keep the examples small because the simulator explicitly stores the entire gate list.

## What the tests establish

* [Circuit tests](test_batch_circuit.py) cover every truth table, ordered address tuple and target pattern for one and two address bits and every positive batch size up to the table length. Each method runs 74,960 exhaustive inputs plus 704 larger cases. The tests check wire legality, every output, clean scratch and one fixed convolution with no Toffolis.
* [Width tests](test_width.py) independently compare 6,336 translated row schedules over the eight-element field with long division, including repeated roots. They check inverse multiplication, erasure of each old residue and every support bit. They also evaluate the seven-term phase identity on all eight bit triples. These are algebraic tests of the [width tradeoff](../science/workspace.md). The gate generator implements the balanced history schedule.
* [Compression tests](test_compression.py) compare direct and compressed probabilities on four addresses for 32 signed rotation lists, including repeated operators. A measured example checks eight prefix and sixteen joint probabilities to twelve decimal places. The branches must add to the prefix probability and the complete process must normalize.

The tests do not enumerate quantum states, establish scaling or prove lower bounds. Exact permutation gates and clean return extend the basis argument to coherent inputs. The [streaming proof](../science/streaming.md) and [feedback proof](../science/feedback.md) supply the information inequalities.

[Scientific guide](../science/README.md) · [Project overview](../README.md)
