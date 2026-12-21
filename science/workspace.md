# How much scratch is needed?

[Scientific guide](README.md) · [Batch construction](batch.md)

Keeping the entire sequence of Horner residues is convenient when the number of powers and rows are balanced. With less space the compiler can instead keep just two residue registers. It must then be able to recover the old residue from the new one.

## A reversible width tradeoff

Use the [batch notation](batch.md). Choose an integer $`1\le b\le\lceil M/K\rceil`$ and let $`g=\lceil M/(Kb)\rceil`$. Use $`b`$ blocks per row and $`g`$ rows. The following costs hold simultaneously.

```math
\begin{aligned}
\text{clean scratch}&=\widetilde O(Kb),\\
T&=\widetilde O(Kb+M/b),\\
\text{all gates}&=\widetilde O(M+K).
\end{aligned}
```

The deterministic compilation cost is $`\widetilde O(M+K)`$ bit operations. At $`b=1`$ the scratch is nearly linear in the number of addresses. Taking $`b=\lceil\sqrt{M/K}\rceil`$ recovers the balanced bounds. This is a sufficient tradeoff. Optimality at fixed width is open.

**The zero-address problem.** The Horner multiplier $`B=z^{Kb}\bmod Q`$ need not have an inverse. Even one zero address makes multiplication by $`z`$ singular in the quotient. To fix this, set one extra high bit of every address to one. Use the same translation in the public polynomial, by interpolating on that coset or shifting every support key. The field already has enough elements. The additive transform on a coset uses its translated starting point.

The new $`Q(0)`$ is nonzero. Write $`Q=Q(0)+zJ`$. In characteristic two,

```math
z^{-1}\equiv J/Q(0)\pmod Q .
```

Obtain the scalar inverse by raising to $`2^w-2`$, then compute $`B^{-1}`$ by powering this inverse of $`z`$ to $`Kb`$ modulo $`Q`$. The exponents have $`O(n)`$ bits. This costs $`\widetilde O(K)`$ operations and scratch, including intermediate history. The argument works with repeated roots, since it only needs $`z`$ to be a unit.

**Erase each old value.** Keep the product tree, the powers through $`A_b=B`$, and the inverse. For each descending row form $`D_j`$ as in the [batch proof](batch.md#delay-the-reductions). With one register holding $`H`$ and a second zero register, do the following.

1. XOR $`H'=(BH+D_j)\bmod Q`$ into the second register. Undo the arithmetic scratch.
2. XOR $`B^{-1}(H'+D_j)\bmod Q`$ into the first register, reducing the sum before multiplying. This clears the first register exactly. Undo that arithmetic scratch too.
3. Reverse the row construction and exchange the register roles.

The only long-lived new value is $`H'`$. After the descent and output XOR, run this whole computation backwards as usual. Forming the powers costs $`\widetilde O(Kb)`$. Each row costs $`\widetilde O(K)`$ T gates and $`\widetilde O(Kb)`$ total gates. The bounds follow from $`Kg\le M/b+K`$ and $`Kbg\le M+Kb`$. The [example compiler](../verification/batch_circuit.py) uses the simpler balanced history schedule.

## A lower bound for a simultaneous batch

The exact worst-case T count for tables with at most $`s`$ ones satisfies, for $`1\le s\le N`$,

```math
T_{\mathrm{batch}}=
\Omega\!\left(nK+\sqrt{s\log_2(2N/s)}\right).
```

This lower bound allows arbitrary table-dependent advice in a unitary circuit. Choose a hard odd-weight table from the [exact sparse proof](sparse-streaming.md#the-same-table-forces-both-terms). Fixing all but the first address reduces the task to a single lookup, giving the square-root term.

Now XOR all $`K`$ target bits into one fresh bit by CNOTs. On zero targets the result is the parity of the $`K`$ table values. By the [Pauli argument](streaming.md#one-stage-sees-a-small-representation) the answer probability can depend on at most $`T+1`$ binary linear forms on $`nK`$ bits. If these have a common nonzero kernel vector, translating the addresses by that vector must preserve the parity for every input.

Each block's change $`f(x+v)\oplus f(x)`$ would then be constant in its own address, by varying that address alone. For a nonzero block shift, constant zero would pair up the support. Constant one would give exactly $`N/2`$ ones. Neither is possible for odd weight when $`n\ge2`$. Thus the masks span the full space and $`T+1\ge nK`$. Taking the larger of the two lower bounds proves the claim.

For dense tables the gap between $`\Omega(nK+\sqrt N)`$ and $`\widetilde O(\sqrt{NK})`$ is substantial in the intermediate regime. At $`K=\lfloor\sqrt N\rfloor`$, the lower bound has exponent one half up to logarithms and the upper bound has exponent three quarters. This gap concerns the batch itself. It does not weaken the separation from immediate streaming answers.
