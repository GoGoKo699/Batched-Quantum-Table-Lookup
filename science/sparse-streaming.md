# Exact streaming for sparse tables

[Scientific guide](README.md) · [Streaming model and compression proof](streaming.md)

Let $`N=2^n`$, $`n\ge 2`$ and $`1\le s\le N`$. Consider Boolean tables with **at most** $`s`$ ones. Every address must be answered correctly, including addresses outside the support. Put

```math
L=\log_2(2N/s).
```

**Theorem.** For $`K`$ requests in the unitary streaming model, the exact worst-case T count is

```math
\Theta\!\left(K(n+\sqrt{sL})\right).
```

The lower bound allows arbitrary table-dependent advice, and only requires the correct bit on each basis input. The upper bound implements coherent XOR with clean scratch restored. Its single-request order is due to [Li et al., Theorem 3.2](https://arxiv.org/pdf/2607.28260). Their expression for constant word size agrees with this one because when $`s\lt L`$, the square-root term is already $`O(n)`$. We give a deterministic version of the hashing construction below. The additional issue for streaming is that a stage can inherit an unrestricted state from earlier processing.

## The same table forces both terms

Choose the largest odd $`w\le\min(s,N/2)`$. Then $`w\ge s/4`$. A nonzero XOR translation partitions the addresses into pairs. No table with odd support can be invariant under such a translation. By the [address parity argument](streaming.md#one-stage-sees-a-small-representation), a stage with $`t`$ T gates has at most $`t+1`$ parity masks. These must span all $`n`$ coordinates, since otherwise a common nonzero kernel vector leaves the output probability unchanged. Thus $`t+1\ge n`$ for every table of weight $`w`$. This part even holds at bit error strictly below one half on every address.

The number of such tables satisfies

```math
\log_2\binom{N}{w}
\ge w\log_2(N/w)\ge sL/8.
```

The first inequality follows by comparing the factors in the binomial product with $`N/w`$. For the second, $`\log_2(N/w)`$ is at least both 1 and $`\log_2(N/s)`$. The [zero-error counting bound](streaming.md#a-counting-bound-with-quantum-advice) shows that if every such table has a stage of cost at most $`t`$, then

```math
sL/8\le D_n(t)
=\binom{t+1}{2}+(n+1)(t+1).
```

Since $`t+1\ge n`$, the right side is $`O((t+1)^2)`$. Taking the hardest table of weight $`w`$ proves the joint lower bound at each stage, regardless of the memory available then.

**Where error matters.** Uniform average error over the full domain can hide an entire sparse table. For a different test, restrict addresses to the first $`s`$ positions and allow arbitrary bits there. Only $`d_0=\lceil\log_2 s\rceil`$ address bits vary. Fixed high bits can be part of the advice. The same entropy proof uses $`s`$ coordinates and $`D_{d_0}(t)`$ in place of $`D_n(t)`$. At fixed average error below one half on those positions, the worst-case cost is therefore $`\Omega(\sqrt s)`$ per stage as $`s`$ grows. This matches a padded dense lookup on the promised addresses. It does not give the exact theorem's full support cost at nonzero error.

## Word lookup used by the construction

For a power-of-two number $`R`$ of rows and $`u\ge 1`$ bits per row, a fixed classical word table can be XORed into a target with

```math
O(\min\{R,\sqrt{Ru}\})
```

T gates. When $`u\ge R`$, decode the row into one-hot flags and write the selected word with CNOTs. Otherwise split the rows into a rectangular array with $`A`$ rows and $`B`$ columns, where $`A B=R`$ and $`A`$ is a power of two within a factor two of $`\sqrt{R/u}`$. Use the [bilinear circuit](streaming.md#a-matching-circuit) with a separate linear map from column flags for each output bit. The row and column decoders and the final controlled writes cost $`O(A+B+Au)`$ T gates including reversal of scratch. Direct linear maps cost $`O(Ru)`$ elementary gates overall. The circuit uses $`O(u+\sqrt{Ru})`$ scratch qubits.

## Separate the support before comparing long keys

The empty table needs no gates. Otherwise choose

```math
d=\min\{n,\lceil 2\log_2 s\rceil\}.
```

An invertible binary change of coordinates splits an address into a prefix of length $`d`$ and a tail of length $`n-d`$, so that all support prefixes are distinct. When $`d=n`$ the identity suffices. Otherwise a random binary linear map into $`d`$ bits has expected number of colliding unordered support pairs below one. Extend a collision-free map to full row rank by enlarging its row span, then complete to an invertible matrix. The case $`s=1`$ allows an empty prefix.

At a level with $`r`$ remaining support prefixes, choose

```math
b=\min\{d,\lceil\log_2(2r)\rceil\}.
```

Use a further invertible transformation of the prefix to form a bucket of $`b`$ bits and a remaining label of $`d-b`$ bits. If $`b=d`$ every bucket is unique among remaining keys. Otherwise a random linear map has expected number of **ordered** colliding pairs at most $`r(r-1)/2^b\le r/2`$. Each key in a nonsingleton bucket accounts for at least one such pair. Choose a map meeting the expectation bound and extend its row span as before. Remove the singleton keys and repeat on the others. Bucket counts are at most $`4r`$ and each level leaves at most half its keys for the next level.

Both map selections can be deterministic. Fix entries of a random binary matrix one at a time, choosing a value that does not increase the conditional expected collision count. For each pair difference, a row's dot product is either determined or still fair, independently across rows. Thus the collision probability is a product of factors from $`\{0,1/2,1\}`$. Summing over pairs gives a polynomial-time classical procedure in $`n`$ and $`s`$.

## One long comparison suffices

For each level perform the following reversible operations.

1. Look up the singleton flag and its remaining label by bucket. Compute a hit bit for a flagged bucket whose label matches the query.
2. XOR that bit into an overall flag. Use the **hit bit as another address bit** in a second word lookup. Its zero half contains zeros and its one half contains the tails of the singleton keys, with zeros elsewhere. XOR the result into a shared tail register. Omit this lookup for an empty tail.
3. Undo the hit computation, first lookup and temporary prefix transformation.

A query prefix can hit at most once, since all support prefixes were separated and each support key is removed once. If no hit occurred, the answer is zero. Otherwise the shared tail is the unique candidate's tail. Flip the target exactly when the overall flag is set and this tail equals the query tail. Undo the levels in reverse order and restore the address coordinates. There is no need to pay for a separate long equality test at every level.

## Cost

At one level the two word lookups together cost

```math
O\!\left(\sqrt{r(1+n-b)}\right)
```

T gates. Since $`r\le 2^b`$, this is at most a constant times $`\sqrt{r\log_2(2N/r)}`$. At level $`i\ge 0`$ write $`r=s2^{-v}`$ with $`v\ge i`$. Then

```math
r\log_2(2N/r)=s2^{-v}(L+v).
```

This is $`O(sL2^{-i/2})`$ because $`L\ge1`$ and $`(1+v)2^{-v/2}`$ is bounded. Taking square roots leaves a summable geometric sequence. All short equality checks together use $`O((1+\log_2 s)^2)=O(\sqrt s)`$ T gates via reversible AND trees. The single long comparison costs $`O(n)`$ T gates. Reversal changes only constant factors.

Scratch is reusable across levels and stages, so $`O(n+\sqrt{sL})`$ clean qubits suffice. Direct CNOT implementation of the binary transformations and the word maps gives $`O(n^2(1+\log_2 s)+sn)`$ elementary gates per request. These are sufficient bounds. Only the T count is asserted optimal here.
