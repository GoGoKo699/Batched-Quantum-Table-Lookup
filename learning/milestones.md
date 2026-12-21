# Thirty milestones for batched quantum table lookup

[Learning guide and book sections](README.md) · [Scientific guide](../science/README.md)

The first twelve milestones build two prerequisites, reversible polynomial arithmetic and the information available to a quantum measurement. The remaining eighteen join them in the batch algorithm and the streaming converse. Each entry names its earlier dependencies, the connection it makes and the relevant source.

## Background and preliminaries

### M01 · What is a table query?

Start with [one address and one target](../science/model.md). Explain why XOR produces a permutation even for a constant table. This supplies the reversible specification for every subsequent construction.

### M02 · Why care about phase?

From M01, compare superposing two addresses with sampling one. A basis permutation with extra signs can alter interference. The [seven-T identity](../science/arithmetic.md#exact-reversible-gates) connects a classical truth table to an exact coherent gate.

### M03 · Which products are expensive?

Using M02, distinguish a fixed binary matrix from an AND of live bits. Trace how CNOT and Toffoli contribute to [two separate gate counts](../science/model.md#resources). This distinction will decide where to reduce a product.

### M04 · How can a bit string be a field element?

From M03, represent a string in a binary basis and interpret addition as XOR. The [field construction](../science/arithmetic.md#a-field-chosen-without-search) provides enough points and makes multiplication by constants linear.

### M05 · How do values become coefficients?

From M04 and [Section 10.2](README.md), explain why distinct public keys determine an interpolant. Contrast its values with the zeros of a [support polynomial](../science/batch.md#put-the-table-into-a-polynomial) to prepare both input formats.

### M06 · What survives division?

From M04, evaluate a polynomial identity at a root of the divisor. This proves the key step in [Section 10.1](README.md) and explains why a small remainder can carry many requested values.

### M07 · Why use a product tree?

From M06, follow an evaluation from parent to child using polynomial divisibility. The [address tree](../science/batch.md#put-the-addresses-into-a-different-polynomial) connects a local remainder to a complete batch without inverting point differences.

### M08 · How can products be fast in characteristic two?

Use M03–M05 and [Section 8.2](README.md). Follow the [two additive cosets](../science/arithmetic.md#public-points-and-the-additive-transform) through evaluation and interpolation. Identify which pointwise factors are known in advance to recover the linear cost rule.

### M09 · Can division have a fixed gate schedule?

From M06 and M08, reverse a monic polynomial and explain the doubling of precision in [Newton division](../science/arithmetic.md#dividing-by-a-live-monic-polynomial). This adapts [Section 9.1](README.md) to superposed inputs with a common length bound.

### M10 · What does a final bit measure?

From M02–M03, move a Clifford past a Pauli measurement and trace the signs from input bit flips. The [rotation description](../science/streaming.md#one-stage-sees-a-small-representation) prepares a way to analyze any decoder.

### M11 · How much information does a table require?

From M01 and M10, consider a message that lets a receiver recover any requested bit. Use the [entropy argument](../science/streaming.md#a-counting-bound-with-quantum-advice) to explain why small average error forces a long message for most tables.

### M12 · Which resources can be shared?

Combine M07–M11 in the [access model](../science/model.md). Explain why the batch can form a common divisor while a streaming stage must act with only memory and the current address. This defines the two problems compared below.

## Narrative and innovation

### M13 · What should be computed once?

Using M05, M07 and M12, derive the linear residue in the [four-entry example](../science/README.md#four-entries-two-addresses). Repeating a request tests the divisibility argument and separates public interpolation from live evaluation.

### M14 · Why split the coefficients into blocks?

From M09 and M13, group powers in steps of the batch size. Each [small power](../science/batch.md#delay-the-reductions) can serve every row. This removes repeated work on the full table polynomial.

### M15 · Where can a reduction be postponed?

From M03, M08 and M14, track the degree of one [unreduced row](../science/batch.md#delay-the-reductions). Show that accumulating fixed products is linear even though reducing each one would involve the live divisor.

### M16 · How do the rows reassemble?

Using M14–M15, expand two rounds of the [Horner recurrence](../science/batch.md#delay-the-reductions). Explain why the multiplier advances by a whole row and gives the same residue as direct division.

### M17 · Which histories must be kept?

From M02, M07 and M16, follow the target XOR through [reversal](../science/batch.md#the-reversible-circuit). Distinguish reusable product scratch from stored rows and explain why no address-dependent garbage survives.

### M18 · What fixes the square root?

From M08–M09 and M17, balance the numbers of powers and rows. Reconcile [T, total gate and width bounds](../science/batch.md#where-the-gates-go) with the [point budget](../science/arithmetic.md#dividing-by-a-live-monic-polynomial). This completes the dense construction.

### M19 · What does sparsity save?

Combine M05 and M18 to replace interpolation by [support roots](../science/batch.md#put-the-table-into-a-polynomial). Account for the zero test, the empty support, and a list shorter than the batch. Separate input scanning from circuit cost.

### M20 · Why can a zero address consume space?

From M16–M17, find the obstruction to inverting a Horner step. Explain how [translation to a coset](../science/workspace.md#a-reversible-width-tradeoff) makes the multiplier a unit even with repeated roots.

### M21 · How can two registers suffice for the recurrence?

From M18 and M20, reconstruct and erase the previous residue using the inverse. Vary the row length in the [width tradeoff](../science/workspace.md) to distinguish a sufficient space budget from a lower bound.

### M22 · Which parities can influence a fresh bit?

From M10 and M12, pull the address flips through the [list of rotations](../science/streaming.md#one-stage-sees-a-small-representation). Identify the masks and why counting them alone cannot force the dense cost.

### M23 · How can unbounded memory fit into a short message?

From M11 and M22, verify the [isometry identity](../science/streaming.md#one-stage-sees-a-small-representation) on one generator. Commutation bits and a reduced quantum state preserve correlations even for dependent generators.

### M24 · Why does the same table stay hard?

Using M11 and M23, apply the [counting bound](../science/streaming.md#a-counting-bound-with-quantum-advice) to the set of all easy tables. Explain why earlier histories simply supply another permitted state, making the bound uniform in the stream length.

### M25 · Can one circuit attain both streaming costs?

From M03 and M24, count the touched wires in an arbitrary circuit and the subset parities in the [matching circuit](../science/streaming.md#a-matching-circuit). This links the information bound to an explicit simultaneous gate budget.

### M26 · Why insist on exactness for sparse streams?

From M19, M22 and M24, compare the zero answer with a correct answer on every key. Use [odd weight and family size](../science/sparse-streaming.md#the-same-table-forces-both-terms) to force both lower-bound terms on one table.

### M27 · How can one long comparison suffice?

Use M25–M26 to trace [hashing and candidate retrieval](../science/sparse-streaming.md#separate-the-support-before-comparing-long-keys). Explain why a final full-key check rejects false positives. This closes the sparse streaming bound.

### M28 · How do measured paths change the encoding?

From M23–M24, encode [each path separately](../science/feedback.md#encode-paths-separately). Recover joint probabilities and bound the variance of their sum. Relate the feedback budget to the distinction between testing a bit and preserving coherence.

### M29 · What lower bound survives batching?

From M22 and M26, combine the targets by parity and rule out constant derivatives for a nonzero shift. The [batch converse](../science/workspace.md#a-lower-bound-for-a-simultaneous-batch) shows why charging the full single-answer cost repeatedly would overreach.

### M30 · When should a compiler wait?

Combine M18–M21 and M24–M29. At a square-root batch size compare the [two access models](../science/model.md#the-separation), the remaining simultaneous gap and the [limits of finite checks](../verification/README.md). Distinguish an asymptotic T saving from a guarantee about runtime on hardware.
