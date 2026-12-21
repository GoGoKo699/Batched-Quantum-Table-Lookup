# One remainder answers many requests

[Scientific guide](README.md) · [Access model](model.md) · [Arithmetic details](arithmetic.md)

The table is known when the circuit is built. The addresses are quantum inputs. This difference determines which polynomial products cost T gates.

## Batch theorem

Let $`N=2^n`$ and $`1\le K\le N`$. Given the classical truth table of any Boolean function, there is an exact Clifford+T implementation of $`O_f^{\otimes K}`$ with the following simultaneous bounds. The tilde hides only polynomial factors in $`n`$.

| Resource | Upper bound |
|---|---|
| T gates, including reversal | $`\widetilde O(\sqrt{NK})`$ |
| Clean work qubits returned to zero | $`\widetilde O(\sqrt{NK})`$ |
| All elementary gates | $`\widetilde O(N)`$ |
| Deterministic classical compilation, bit operations | $`\widetilde O(N)`$ |

With a list of $`s`$ distinct keys carrying ones and zeros elsewhere, replace the first two bounds by $`\widetilde O(\sqrt{sK}+K)`$ and the last two by $`\widetilde O(s+K)`$. The sparse statement covers all addresses. If given a dense input file, add its scan to classical preparation.

### Put the table into a polynomial

Work over a binary field of degree $`w=O(n)`$ with at least $`2N`$ elements. Embed addresses as distinct field elements by padding with zeros. Write $`z`$ for the polynomial variable. Either of two public polynomials $`F`$ works.

* **Dense interpolation.** Interpolate the bits as field values on the address subspace. The unique interpolant has degree strictly below $`N`$. Read the low bit of its value.
* **Support roots.** Given the set $`S`$ of one-keys, form $`F(z)=\prod_{u\in S}(z-u)`$. Its value vanishes exactly at one-keys. Read a reversible field zero test. The empty support gives the identity circuit.

Let $`M`$ be the length of the coefficient vector, padded to $`N`$ or $`s+1`$ respectively. The [arithmetic construction](arithmetic.md) computes these public coefficients in $`M\,\mathrm{poly}(n)`$ bit operations.

### Put the addresses into a different polynomial

On a basis input with addresses $`x_1,\ldots,x_K`$, build a balanced product tree with leaves $`z-x_i`$. Retain the nodes. Its root is

```math
Q(z)=\prod_{\ell=1}^{K}(z-x_\ell).
```

One residue $`H=F\bmod Q`$ determines every answer. Propagate it down the tree by taking the remainder at each child. Each child polynomial divides its parent, so every leaf returns $`F(x_\ell)`$. The argument uses divisibility alone. Equal addresses, including a batch of identical addresses, cause no singular division.

Taking the remainder of the original long table polynomial by ordinary fast division would still involve arithmetic on the scale of the table. The savings come from the next step.

## Delay the reductions

Set $`r=\lceil\sqrt{M/K}\rceil`$ and use zero padding to write

```math
F(z)=\sum_{j=0}^{r-1}\sum_{i=0}^{r-1}
a_{ij}(z) z^{K(i+rj)},
```

where each block $`a_{ij}`$ has degree below $`K`$. The coefficients of every block are known constants. Compute

```math
A_i=z^{Ki}\bmod Q,\quad 0\le i\le r.
```

Start at one, shift the coefficients up by $`K`$ positions at each step, and reduce by the monic $`Q`$. Keep all the powers. For each row $`j`$ form the ordinary polynomial

```math
D_j=\sum_{i=0}^{r-1} a_{ij}A_i .
```

**Stop before reducing.** Each product with a fixed block is binary linear in the wires holding $`A_i`$. The row has at most $`2K-1`$ coefficients and needs only Clifford gates. This remains true even though the powers themselves depend nonlinearly on the inputs. Reduction by the live $`Q`$ after each term would lose the saving.

Start $`H=0`$. For $`j=r-1,\ldots,0`$ compute successive residues by Horner's rule,

```math
H \gets (H A_r+D_j)\bmod Q .
```

This assignment uses fresh work for each new value. Modulo $`Q`$, the multiplier represents $`z^{Kr}`$ and the row represents the inner sum with the common factor $`z^{Krj}`$ removed. Expanding the recurrence therefore gives $`H=F\bmod Q`$. This is a block version of [Paterson–Stockmeyer evaluation](../references/README.md), with one common modulus formed from the inputs.

## The reversible circuit

1. Compute the tree, powers, rows and successive residues. For each fixed-block product, compute it in temporary storage, XOR it into the row and immediately reverse that product. Keep the row register.
2. Descend the tree and form the output bits. Copy by XOR into the supplied target wires. Neither targets nor their initial values participated in the arithmetic.
3. Run the entire arithmetic circuit backwards. The only surviving change is the requested XOR.

Each gate in the reversible description is an exact basis permutation with no relative phase. Clean return and the specified action on every basis vector give the tensor-product oracle on arbitrary joint inputs, also with a reference.

## Where the gates go

A length-$`K`$ product or monic reduction costs $`K\,\mathrm{poly}(n)`$ gates. The tree uses $`O(K)`$ coefficients per level with $`O(1+\log K)`$ levels. There are $`O(r)`$ power and Horner steps and $`r^2`$ fixed-block contributions. Therefore

```math
\begin{aligned}
T,\ \text{scratch}&=\widetilde O(Kr),\\
\text{all gates}&=\widetilde O(Kr^2).
\end{aligned}
```

The scratch bound uses the immediate reversal of each fixed-block product. Storing all their gate histories simultaneously would give the wrong width. A classical compiler can emit and reverse a stored list of gates, with wire indices of $`O(n)`$ bits. Field and transform constants can be generated in polynomial time per coefficient. Finally, $`Kr\le\sqrt{MK}+K`$ and $`Kr^2\le 2(M+K)`$, which proves the table of costs.

[Scratch tradeoff and lower bounds](workspace.md) · [Reproduce the gates](../verification/README.md) · [Why streaming is different](streaming.md)
