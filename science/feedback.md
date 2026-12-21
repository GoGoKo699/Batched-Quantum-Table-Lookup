# How much feedback can a streaming decoder use?

[Scientific guide](README.md) · [Streaming theorem](streaming.md)

When each answer can use $`a`$ measurement bits, the T cost for a **classical bit test** falls by a factor of order $`2^{a/2}`$ over a broad range. This gives a necessary feedback budget for coherent lookup as well. The bit-test shortcut itself destroys superpositions.

## The feedback budget

Use the [streaming model](streaming.md) with fresh independent uniform computational-basis addresses and zero targets. The device may start with free advice of any finite size prepared for the entire table, and retain memory and classical history. These are independent of the next address.

Within each answer allow up to $`a`$ binary Pauli measurements with the usual projective state update on any path, with arbitrary classical control from their outcomes. Count each bit of a simultaneous readout. Exclude the final measurement of the designated answer qubit used to score correctness. Classical control has no other access to the address. Fresh ancillas can be allocated in advance and discarded systems left untouched.

Require bit error at most a fixed $`0\le\delta\lt 1/2`$ for each answer, averaged over addresses and histories. For all but a fraction $`2^{-\Omega_\delta(N)}`$ of the $`N=2^n`$ entry tables, the expected number $`B`$ of T or inverse T gates in **each** answer satisfies

```math
B+n\ge c_\delta\sqrt{N/2^a}.
```

The same tables work for every budget and stream length. Whenever $`2^a=o(N/n^2)`$, this gives a lower bound of order $`\sqrt{N/2^a}`$. To match it for the bit test, measure the first $`a`$ address bits and apply the [single-read circuit](streaming.md) to the selected subtable.

If the total expected T cost for $`K\le N`$ answers is at most $`\sqrt{NK}\,p(n)`$ for a polynomial $`p`$, summing the bound requires

```math
a\ge \log_2 K-O(\log(n+2)).
```

## Encode paths separately

Fix earlier history and random coins. First cap every path at $`t`$ T gates. In the resulting binary tree consider one prescribed leaf. Pull Cliffords through its rotations and measurements, carrying the accumulated Clifford forward using the projector identity

```math
\Pi_b(P)C=C\Pi_b(C^\dagger P C).
```

Conjugate the final answer observable in the same way. Moving the address flips through this path gives one sign mask per Pauli, including those defining the outcome projectors.

The path uses at most $`m=t+a+1`$ Paulis. Apply the [streaming compression isometry](streaming.md) to just these generators on the zero-address state. Its intertwining identity holds for rotations and outcome projectors, since both are linear combinations of the identity and their Pauli. Store the masks, commutation bits, operation types, required outcomes and compressed state. For a requested address, the decoder follows this path until a measurement disagrees or the leaf is reached. Its indicator is one exactly when the prescribed path occurs **and** the final answer is one. The mean is the original joint probability, without conditioning on reaching the leaf.

**Why rare leaves are affordable.** Use independently prepared encodings for the at most $`2^a`$ leaves. For any fixed address, sum their independent indicators to obtain $`S`$. If the actual circuit answers one with probability $`p`$, then

```math
\mathbb E S=p,\qquad
\mathrm{Var}(S)\le p\le1 .
```

Average $`R`$ independent repetitions, clip the average to the unit interval and return one with the resulting probability. Clipping cannot increase distance from $`p`$, so the output probability differs from $`p`$ by at most $`1/\sqrt R`$. For this information bound choose one successful circuit and initial state per encodable table. The encoder can specify a tensor product of the associated compressed states mathematically. No copying operation on unknown advice is assumed.

## Count tables and remove the cap

Choose $`\eta`$ and $`\gamma`$ trisecting the interval from $`\delta`$ to $`1/2`$ in increasing order and a constant $`R`$ with $`1/\sqrt R\le\gamma-\eta`$. Thus a tree with average error at most $`\eta`$ yields a decoder with error at most $`\gamma`$. For $`a\le n`$, the encoding length, including padding and path tags, is

```math
O_\delta(2^a(t+n)^2).
```

Indeed each path needs at most $`nm`$ mask bits, $`\binom{m}{2}`$ commutation bits, $`O(m)`$ instruction bits and $`Rm`$ qubits. Pad to the maximum path length and leaf count with marked unused slots. Cross-path commutation bits are unnecessary.

For fixed $`a`$ use the largest nonnegative integer cap with $`t+n\le c\sqrt{N/2^a}`$, if one exists. For sufficiently small $`c=c(\delta)\gt0`$ the length is at most $`N(1-h_2(\gamma))/2`$. The [entropy bound](streaming.md) then excludes error at most $`\eta`$ for the original capped tree on all but an exponentially small fraction of tables. A union over $`n+1`$ budgets preserves that estimate.

For expected cost $`B`$, truncate just before exceeding

```math
t=\left\lfloor B/(\eta-\delta)\right\rfloor,
```

returning zero on truncation (a constant leaf with observable $`+I`$). The extra error is at most $`B/(t+1)\le\eta-\delta`$. Some fixed history and random seed attain error at most $`\eta`$ on the still uniform address. On a hard table this forces $`t+n\gt c\sqrt{N/2^a}`$, proving the stated bound. For $`a\gt n`$ it is immediate.

## Why the restriction matters

[Girish et al., Theorem 10](https://arxiv.org/pdf/2510.07246) relate the sum of magic gates and measurements to two-way communication. The serial protocol of [Huggins, Khattar and Wiebe, Appendix F](https://arxiv.org/pdf/2506.00132) measures an address-sized register and corrects a random shift.

With unrestricted feedback and free arbitrary advice, even coherent lookup can use zero **online** T gates. Preload $`T|+\rangle`$ for each T gate. Apply a CNOT from data to resource and measure the resource in the computational basis. Outcome zero applies T. Outcome one applies inverse T up to global phase, corrected by S. Inverse T equals $`S^\dagger T`$. The cost moves into the supplied states and measurement outcomes.
