# Batched quantum table lookup

**How many T gates can we save by waiting for all the addresses?** Consider one classical table of $`N=2^n`$ bits. The circuit knows the table. Its inputs are $`K`$ quantum addresses, possibly entangled, and $`K`$ target qubits. Each target must receive its table bit by XOR. Repeated addresses are allowed.

At $`K=\lfloor\sqrt N\rfloor`$, one exact circuit answers the whole batch with $`\widetilde O(N^{3/4})`$ T gates. Releasing each answer before the next address arrives costs order $`N`$ T gates in the worst case for unitary circuits, even with an arbitrarily large quantum state prepared for the table in advance.

## What changes with timing?

For $`1\le K\le N`$, the tilde hides powers of $`\log_2 N`$. Costs count T and inverse T equally. Total gates include elementary Clifford operations.

| Access to the addresses | T gates | Total gates |
|---|---|---|
| [All at once](science/batch.md), exact upper bounds | $`\widetilde O(\sqrt{NK})`$ | $`\widetilde O(N)`$ |
| [One at a time](science/streaming.md), worst case | $`\Theta(K\sqrt N)`$ | $`\Theta(KN/\log_2 N)`$ |

The batch uses $`\widetilde O(\sqrt{NK})`$ clean work qubits and restores them. A deterministic classical compiler uses $`\widetilde O(N)`$ bit operations. There is no call to a quantum memory oracle. For a table supplied as a list of $`s`$ one-keys, the [support construction](science/batch.md) uses $`\widetilde O(\sqrt{sK}+K)`$ T gates. [Sparse streaming](science/sparse-streaming.md) has a separate tight exact bound.

## Two ideas behind the gap

**Share a remainder.** Encode the table as a fixed polynomial. Form one polynomial whose roots are the requested addresses. Reducing the first polynomial modulo the second preserves every requested value. Group the coefficients into blocks and add products with fixed coefficients **before** reduction. These additions and fixed products use only Clifford gates. See the [four-entry example](science/README.md#four-entries-two-addresses).

**Limit what the next answer can see.** With few T gates, only a short list of Pauli operators from the stored state matters for a fresh address. A [quantum random access code](science/streaming.md) can preserve the answer probabilities using this small description. Most tables cannot fit in such a short message. The same hard table keeps charging the device at every stage.

## Limits and open question

The [model](science/model.md) prices logical gates with unrestricted connectivity. The streaming lower bound survives fixed average bit error below one half on uniform basis requests. Intermediate measurement changes the conclusion. With [limited feedback](science/feedback.md) we prove a necessary budget, and the matching shortcut for a classical bit test measures part of the address. It destroys coherence.

**What is the optimal simultaneous T count?** For dense tables we show a [lower bound](science/workspace.md) of $`\Omega(nK+\sqrt N)`$. The gap to the upper bound remains open. The asymptotic result also leaves practical crossover sizes and constant-factor savings on two calls unresolved.

## Read and reproduce

* [Scientific guide and proofs](science/README.md) · [Related work and bibliography](references/README.md)
* [Learning guide](learning/README.md) · [30 milestones](learning/milestones.md) · [Navigation for language models](llms.txt)

The [gate compiler and checks](verification/README.md) use only the Python standard library. From the repository root run

```sh
python3 verification/batch_circuit.py
python3 -m unittest discover -s verification -v
```

The checks exercise finite circuits, register restoration and probability identities. The asymptotic bounds come from the proofs.

## Purpose and contact

This repository serves as a record of the work and a guide for the author’s self-directed learning. For discussion or potential collaboration, please contact Ruge Lin at [gogoko699@gmail.com](mailto:gogoko699@gmail.com).
