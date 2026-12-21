# From a truth table to a shared circuit

[Project overview](../README.md) · [Learning guide](../learning/README.md) · [Prior work](../references/README.md)

A compiler can wire a known bit string into a circuit using only X gates. The expensive part is selecting entries with quantum addresses. When all the addresses arrive together, they can jointly determine **which small polynomial will suffice**.

## Four entries, two addresses

Work in the four-element field with $`u^2=u+1`$, so $`u^3=1`$. This tiny hand calculation needs only the field itself. The general fast multiplication routine uses extra field points. Let the table contain a one only at zero. A dense interpolant is

```math
F(z)=1+z^3.
```

Request zero and $`u`$. The root polynomial $`Q=z(z+u)`$ gives $`z^2\equiv uz`$. Thus $`z^3\equiv u^2z`$, and the one linear remainder

```math
H(z)=1+u^2z
```

gives $`H(0)=1`$ and $`H(u)=0`$. Starting with targets $`(1,1)`$ therefore yields $`(0,1)`$.

Here the block size is two. The first row has blocks $`1`$ and $`z`$. Multiplying the second block by $`A_1=z^2\bmod Q=uz`$ gives the **unreduced** row $`1+uz^2`$. The row is a linear combination of the powers' wires and constants. One final reduction gives the stated $`H`$. For longer tables, many block products can share that reduction.

Now request $`u`$ twice. Then $`Q=(z+u)^2=z^2+u^2`$, so the same $`H`$ works. Both leaves return zero. No step divides by the difference of the addresses. A coherent superposition of these two batches follows the same gate list, and reversing the arithmetic erases the branch-dependent work registers.

## Proof route

1. [Access and cost model](model.md) fixes the order of arrivals, permitted memory and correctness tests.
2. [Batch construction](batch.md) groups the table into a square of blocks. [Arithmetic](arithmetic.md) supplies a field, a binary linear transform, monic division and an exact Toffoli implementation. These steps justify counting total gates as well as T gates.
3. [Workspace](workspace.md) makes the row recurrence invertible after translating the addresses. Its final section uses the streaming proof to give a simultaneous lower bound.
4. [Streaming](streaming.md) compresses the relevant part of an arbitrary stored state. The information bound applies to one request and therefore to each stage separately.
5. [Sparse streaming](sparse-streaming.md) prices exact answers on rare keys. [Feedback](feedback.md) handles a bounded number of measured bits, retaining the probabilities of complete branches.

## What can a device exploit?

When the batch size is a fixed power of the table size with exponent strictly between zero and one, the construction spends fewer T gates asymptotically than separate worst-case queries or a direct implementation of a full sorting pass through table records. The table still appears in the linear gates. On hardware where connectivity, depth or Clifford operations dominate, saving T gates alone may give little speedup. A simulation can exploit the result only where several addresses are jointly available. A later address computed from an earlier answer can impose a real sequential dependency.

[Run the gate checks](../verification/README.md) · [Compare models in the literature](../references/README.md)
