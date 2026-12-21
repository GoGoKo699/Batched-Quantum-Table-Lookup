# What the polynomial arithmetic costs

[Scientific guide](README.md) · [Batch construction](batch.md) · [Gate compiler](../verification/batch_circuit.py)

The batch circuit evaluates polynomials at two kinds of points. **Public points** let the compiler multiply polynomials cheaply. **Live points** are the quantum addresses. They can coincide, so the circuit uses only monic division to pass from a polynomial to its values there.

Let $`N=2^n`$ and $`1\le K\le N`$. Length counts coefficient slots, including leading zeros. For the calls in the batch circuit, a product with output length $`L`$ or a monic remainder with dividend length $`L`$ needs at most

```math
\begin{aligned}
T&=O(Lw^2),\\
G&=O(Lw^2\log^2(2L))
\end{aligned}
```

for field degree $`w=O(n)`$. Here $`G`$ includes the T gates. Keeping a fresh wire for each intermediate bit takes $`O(G)`$ scratch. A product with one public factor uses **zero T gates**. The proof below accounts for the exact reversible implementation.

## A field chosen without search

Read the bits of a word, low bit first, as coefficients in a polynomial basis over $`\mathbb F_2`$. Zero extension embeds the addresses in a field with at least $`2N`$ elements. The field addition is XOR.

The compiler takes the least power of three $`d`$ with $`2d\ge n+1`$, sets $`w=2d`$ and uses the modulus

```math
u^{2d}+u^d+1.
```

Its roots have order $`3d`$, since multiplying by $`u^d-1`$ gives $`u^{3d}-1`$ and the two factors have no common root. The degree of each root is the multiplicative order of 2 modulo $`3d`$, by the Frobenius orbit. This order is $`2d`$. Indeed, the power of three dividing $`4^{3^j}-1`$ is exactly $`3^{j+1}`$. Each cubing adds a factor of three because $`a^2+a+1`$ is divisible by three exactly once for $`a\equiv1\pmod 3`$. The order divides $`2d`$, is even, and for $`d\gt1`$ cannot divide $`2d/3`$. This proves irreducibility. For $`n+1\in\{3,4\}`$ the compiler instead uses $`w=4`$ and $`u^4+u+1`$, which has neither a binary root nor the irreducible quadratic factor $`u^2+u+1`$.

A field multiplication forms the binary convolution with at most $`w^2`$ ANDs. Descending elimination of high powers uses only XORs. Both steps together cost $`O(w^2)`$ bit operations. With one public operand each AND simply selects a bit or zero.

## Public points and the additive transform

This is the additive FFT approach of Wang and Zhu and [Cantor](https://doi.org/10.1016/0097-3165(89)90020-4), also discussed by [Gao and Mateer](https://www.math.clemson.edu/~sgao/papers/GM10.pdf). The following recurrence specifies the version used here.

For a power of two $`d`$, let $`V_d`$ be the subspace of the first $`d`$ binary labels. Write $`e_d`$ for the element labeled $`d`$ when doubling this space. The vanishing polynomial of $`V_d`$ satisfies

```math
\begin{aligned}
L_d(z)&=\prod_{v\in V_d}(z+v),\\
L_1(z)&=z,\\
L_{2d}(z)&=L_d(z)^2+L_d(e_d)L_d(z).
\end{aligned}
```

Indeed, the two halves are $`V_d`$ and $`e_d+V_d`$. Inductively, $`L_d`$ is additive because its exponents are powers of two. Translating its argument adds a constant. The second half therefore contributes the factor $`L_d(z)+L_d(e_d)`$. Multiplying the two factors gives the recurrence and preserves this form.

At a node for $`a+V_{2d}`$, split a polynomial of degree below $`2d`$ by monic division,

```math
F=R+L_d H,\qquad \deg R,\deg H\lt d.
```

On the two children $`L_d`$ equals $`c_0=L_d(a)`$ and $`c_1=c_0+L_d(e_d)`$, respectively. Recurse on $`R_i=R+c_i H`$ until each leaf holds one value. To interpolate, reverse the recursion with

```math
\begin{aligned}
H&=(R_0+R_1)/L_d(e_d),\\
F&=R_0+(L_d+c_0)H.
\end{aligned}
```

The denominator is public and nonzero because $`e_d\notin V_d`$. The compiler computes its inverse by raising it to $`2^w-2`$. Every map on live coefficients in either transform is binary linear.

There are at most $`1+\log_2 d`$ possible nonzero terms in $`L_d`$. Division and reconstruction at one node therefore cost $`O(d\log(2d))`$ additions and public scalar multiplications. Summing over the levels costs $`O(p\log^2(2p))`$ such operations on $`p`$ points.

For a product of length $`L`$, round up to the next power of two $`p\ge L`$. Pad, evaluate each factor, multiply the $`p`$ pairs of values and interpolate. A polynomial of degree below $`p`$ is determined by its values at these $`p`$ distinct points. Consequently interpolation returns the ordinary product without wraparound. Only the pointwise products can need ANDs, giving the stated gate bounds.

## Dividing by a live monic polynomial

We use Newton division and multipoint evaluation as in von zur Gathen and Gerhard, [*Modern Computer Algebra*](https://doi.org/10.1017/CBO9781139856065), §§9.1 and 10.1. Let $`A`$ have length $`L`$ and let $`B`$ be monic of degree $`d`$. If $`L\le d`$, return $`A`$. Otherwise put $`m=L-d`$ and reverse the coefficient lists at their declared lengths, obtaining $`A^*,B^*`$. In $`A=Bq+R`$, reversal moves the remainder entirely above the first $`m`$ slots. Thus the reversed length-$`m`$ quotient is

```math
q^*=A^*(B^*)^{-1}\bmod z^m.
```

The constant term of $`B^*`$ is one. Start its inverse with $`g=1`$ at precision $`h=1`$. Replace $`g`$ by $`B^*g^2`$ truncated to $`\min(2h,m)`$ coefficients. In characteristic two,

```math
1-B^*(B^*g^2)=(1-B^*g)^2,
```

so the number of correct slots doubles up to the requested precision. Reverse the quotient back and keep the low $`d`$ slots of $`A+Bq`$. At every update, truncate the divisor too, before the multiplication. The doubling lengths sum to $`O(m)`$. Forming the quotient and computing its product with the original divisor then cost two products of length at most $`2L`$ each. This proves the remainder bounds.

**Point budget.** In the [batch circuit](batch.md), products forming the address or support tree have length at most $`N+1`$. Row and Horner products have length at most $`2K-1`$. All divisions there have $`m\le K`$ and $`L\le 2K`$. Even in the last Newton update, $`h`$ is a power of two strictly below $`m\le N`$, so $`h\le N/2`$. The full product of the truncated divisor with the square has length at most $`4h-2\le 2N`$. Forming the reversed quotient needs at most $`2m-1`$ slots, and its product with the original divisor needs $`m+d=L`$ slots. Rounding any of these lengths up still fits the field.

## Trees and compilation

Split each list of $`k\gt1`$ live points into groups of sizes $`\lfloor k/2\rfloor`$ and $`\lceil k/2\rceil`$. Multiply the leaf factors $`z+x_i`$ upward. Pass residues downward by reducing modulo each child product. Each child divides its parent even for repeated points, so each leaf returns the correct value. Each level processes $`O(K)`$ slots and there are $`O(\log(2K))`$ levels. The total is $`O(Kw^2\log(2K))`$ T gates and $`O(Kw^2\log^3(2K))`$ elementary gates.

Dense preprocessing interpolates on the first $`N`$ labels. Sparse preprocessing multiplies the $`s`$ public support factors by the same balanced tree rule. These steps cost $`N\,\mathrm{poly}(n)`$ and $`(s+1)\,\mathrm{poly}(n)`$ classical bit operations, respectively. An explicit support list can be sorted and deduplicated by comparisons before building the tree, with its reading and sorting costs charged to the supplied list length.

For the classical bounds use random-access memory with bit costs, including $`O(n)`$ bits per index. Each transform node needs polynomial work in $`n`$ to generate its sparse coefficients and public constants. For example, its inverse scalar takes $`O(w)`$ field operations by repeated squaring and multiplication. Every gate instruction can likewise be written in polynomial time in $`n`$. These estimates permit a deterministic array or balanced tree for temporary compiler data. No quantum access to the classical table is required during execution.

## Exact reversible gates

Compute each bit into fresh zero workspace by X, CNOT and Toffoli. XOR the requested results into their destinations, then undo the computation in reverse order. Temporary fixed-factor products in a row are erased individually after accumulation. This doubles their computation cost and lets the next term reuse the same wires.

For bits $`a,b,c`$, [Selinger’s parity identity](https://arxiv.org/pdf/1210.0974#page=2) gives

```math
\begin{aligned}
4abc={}&a+b+c+(a\oplus b\oplus c)\\
&-(a\oplus b)-(b\oplus c)-(a\oplus c).
\end{aligned}
```

Apply T to each positive parity and inverse T to each negative parity, computing and undoing the parities with CNOTs. Each T contributes an exponent of one in units of $`\pi/4`$ when its input is one. The phase is exactly $`(-1)^{abc}`$. Conjugating the target by Hadamards gives Toffoli with seven T or inverse T gates and no residual phase. The resulting basis permutation therefore acts correctly on superpositions and on inputs entangled with a reference.
