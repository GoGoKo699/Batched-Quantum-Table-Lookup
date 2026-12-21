# How to read the construction

[30 milestones](milestones.md) · [Four-entry example](../science/README.md#four-entries-two-addresses) · [All proofs](../science/README.md)

Start with a question about division. Suppose a polynomial is too long to evaluate cheaply and you need its values at just a few points. Which of its coefficients can you throw away? The answer depends on the points. In this problem the points are quantum inputs, so the circuit has to compute that answer coherently.

## Educational anchor

Joachim von zur Gathen and Jürgen Gerhard, [*Modern Computer Algebra*, third edition](https://doi.org/10.1017/CBO9781139856065), Cambridge University Press, 2013. The [publisher’s contents](https://assets.cambridge.org/97811070/39032/frontmatter/9781107039032_frontmatter.pdf) locate the sections below. Access to the full book may require a library. The project gives its arithmetic proofs in full.

Read §10.1 first for the idea, then §§8.2 and 9.1 to understand its cost. Section 10.2 explains what changes when the compiler starts with a truth table.

| Book section | Translate the classical operation | Project step |
|---|---|---|
| §10.1, p. 295 | Replace the list of evaluation points by the live address registers. A node stores the product of its linear factors. | [Remainder descent](../science/batch.md#put-the-addresses-into-a-different-polynomial) uses child divisibility even for repeated points. |
| §8.2, p. 227 | Transform, multiply pointwise and invert. In a binary field the multiplicative group has odd order, so powers of two require a different choice of points. | [Additive transform](../science/arithmetic.md#public-points-and-the-additive-transform) uses a vector subspace and its cosets. |
| §9.1, p. 257 | Reverse the monic divisor and compute a truncated inverse. Its constant term is always one. | [Live division](../science/arithmetic.md#dividing-by-a-live-monic-polynomial) has fixed lengths on every component of the superposition. |
| §10.2, p. 299 | Recover coefficients from values on the distinct public grid of all keys. | [Table encoding](../science/batch.md#put-the-table-into-a-polynomial) happens once on classical data. A sparse list can use a product instead. |

## Where quantum cost enters

A fixed field multiplier is a binary matrix. To see this, write its input as a sum of basis vectors. The product is the same sum of their precomputed images. Each output coordinate is a parity of the input bits, which CNOTs can write into a zero register.

Now allow the multiplier to be a second input. A single product of two variable bits already computes AND, which a network of X and CNOT gates cannot express. Count the two kinds of multiplication separately. In the [row formula](../science/batch.md#delay-the-reductions), first mark the coefficients available to the compiler. Then mark every divisor that depends on the addresses. This explains why delaying reduction changes the T count.

An additional distinction is reversibility. In the [four-entry example](../science/README.md#four-entries-two-addresses), multiplication by the variable modulo the address polynomial loses information when zero is among the roots. The [width tradeoff](../science/workspace.md) translates every key off zero so that old residues can be erased one at a time.

## From circuits to limits

The book supplies the polynomial algorithms. The streaming argument needs a different idea. Follow one measured bit backwards through a Clifford circuit. It becomes a Pauli observable. Each T gate adds a Pauli rotation, so a small list of signs and commutation relations controls how the input affects the answer. The [compression proof](../science/streaming.md) turns this observation into a quantum encoding of the table. The [probability tests](../verification/test_compression.py) show why replacing that encoding by a list of individual expectation values would miss correlations.

Finish by comparing a request drawn uniformly at random with a request promised to hit a rare one-key. The [sparse theorem](../science/sparse-streaming.md) uses exact correctness on **all** keys. A device answering zero everywhere can already pass a weak average-error test on a sufficiently sparse table.
