# Why a fresh address costs again

[Scientific guide](README.md) · [Sparse tables](sparse-streaming.md)

A device knows the entire table in advance. It can store an arbitrarily large quantum state prepared specially for that table. How much of this state can a short Clifford+T circuit actually use when the next address arrives?

## The streaming theorem

Let $`N=2^n`$ with $`n\ge 2`$. The same fixed Boolean table serves $`K`$ requests. In each stage the device receives a fresh address on designated wires and must release its answer on a designated qubit before the next address arrives. The circuit at that stage may depend on the table, the stage and the length of the stream. It is a fixed unitary Clifford+T circuit. The device can retain arbitrary quantum memory between stages. We even allow free, table-dependent initial advice of any finite size. The memory at the start of a stage is independent of the fresh test address.

The upper bound implements the exact coherent XOR operation on the address and an arbitrary target, returning all scratch qubits clean. For the lower bound it suffices to give the device a uniformly random computational-basis address and a zero target, then test the released qubit in the computational basis. Require error at most a fixed $`0\le\delta\lt 1/2`$ at each stage. Even averaging over independent uniform earlier addresses is allowed.

**Theorem.** As $`n`$ grows, uniformly in $`K\ge 1`$, the worst-case streaming costs over tables are

```math
\begin{aligned}
T_{\mathrm{stream}}&=\Theta_\delta(K\sqrt N),\\
G_{\mathrm{stream}}&=\Theta_\delta(KN/\log_2 N).
\end{aligned}
```

Here $`T`$ counts T and inverse T gates. The total $`G`$ counts all gates in a fixed finite one- and two-qubit Clifford+T library with all-to-all connectivity. The same circuit attains both upper bounds. Except for a fraction $`2^{-\Omega_\delta(N)}`$ of tables, **each table forces both lower bounds for every stream length**.

We exclude intermediate measurement and classical feedforward. With free advice containing enough magic states, adaptive injection could replace every online T gate by a Clifford circuit with measurement and a conditional correction. The theorem prices the stated unitary interface.

## One stage sees a small representation

Consider a circuit with at most $`t`$ T gates. Let $`m=t+1`$. Moving every Clifford to the end turns each T or inverse T, up to global phase, into a rotation

```math
R(P)=\exp(-i\pi P/8)
```

about a signed Hermitian Pauli string. Conjugate the output Z by the final Clifford and call the result $`P_m`$. Denote the rotation axes in execution order by $`P_1,\ldots,P_t`$, padding with identity axes as needed. These operators act on **all** wires, including the address. For an address $`x`$, the initial state is the translate of the zero-address state $`\sigma`$ by the bit flips $`X^x`$ on those wires. Moving these flips through the circuit and observable replaces every generator by

```math
P_j(x)=(-1)^{a_j\cdot x}P_j.
```

The mask $`a_j`$ records which address factors are Y or Z. Thus the entire response depends on at most $`m`$ address parities. This is the unitary parity argument of [Girish, May, Parham and Yuen, §3.2](https://arxiv.org/pdf/2510.07246). A bound on the number of parities alone saturates at $`n`$. We also need to bound the information that can be supplied by the advice.

Let $`G_{jk}`$ be 1 if $`P_j`$ and $`P_k`$ anticommute and 0 otherwise. For a binary string $`u`$ of length $`m`$, take the product in increasing index order and define

```math
\begin{aligned}
P(u)&=P_1^{u_1}\cdots P_m^{u_m},\\
W&=2^{-m/2}\sum_u |u\rangle\otimes P(u)^\dagger,\\
Q_j&=X_j\prod_{k\lt j} Z_k^{G_{jk}}.
\end{aligned}
```

The map $`W`$ is an isometry because each $`P(u)`$ is unitary. The new generators $`Q_j`$ act only on the added $`m`$ qubits. Commuting $`P_j`$ past the earlier factors gives

```math
P_j P(u)=(-1)^{\sum_{k\lt j} G_{jk} u_k}
P(u\oplus e_j).
```

Taking adjoints and relabeling the summation index in $`W`$ proves

```math
(Q_j\otimes I)W=WP_j.
```

This identity extends to products and rotations. It holds even if the original generators have dependencies or signs. The reduced state

```math
\tau=\mathrm{Tr}_{\mathrm{old}}(W\sigma W^\dagger)
```

therefore reproduces the complete output **probability** for every basis address. On $`\tau`$, apply the rotations about the parity-signed $`Q_1,\ldots,Q_t`$, then measure the parity-signed $`Q_m`$. The signs here are the factors $`(-1)^{a_j\cdot x}`$.

The decoder needs only the $`nm`$ mask bits, one commutation bit per unordered pair, and $`m`$ qubits. Counting a classical bit as one qubit, its encoding length is

```math
D_n(t)=\binom{m}{2}+(n+1)m.
```

The isometry serves an information bound. The device need never implement it.

## A counting bound with quantum advice

Let $`\mathcal F`$ be the family of tables served at average bit error at most $`\delta`$ by some such stage. Take a uniform table $`F`$ from this family and encode one suitable circuit and state as above in register $`B`$. For each index $`i`$, a decoder using $`B`$ estimates $`F_i`$ with error $`p_i`$ averaged over the family. The average of these errors is at most $`\delta`$.

By the [quantum random access code argument of Nayak](https://arxiv.org/abs/quant-ph/9904093), the classical information in $`B`$ is at most its length. For clarity, all entropies below are in bits. The chain rule and strong subadditivity, followed by data processing under each decoding measurement and binary Fano, give

```math
\begin{aligned}
H(F\mid B)&\le\sum_i H(F_i\mid B)\\
&\le\sum_i h_2(p_i)\\
&\le N h_2(\delta).
\end{aligned}
```

The final step uses concavity of binary entropy and its monotonicity up to one half. Independence of the table bits is unnecessary. Since $`I(F:B)\le D_n(t)`$,

```math
\log_2 |\mathcal F|\le D_n(t)+Nh_2(\delta).
```

Taking $`t=\lfloor c\sqrt N\rfloor`$ with $`c^2/2\lt 1-h_2(\delta)`$ leaves an exponentially small fraction of all tables. The bound covers every advice state, even a mixed state obtained by tracing out previously released answers.

For **total gate count**, a stage of $`g`$ elementary gates touches at most $`2g`$ non-address wires, plus a possible untouched output wire. Relabel these locally and trace out the others. Encode their initial reduced state, the gate list, and the output index. The total length is

```math
O((g+1)\log_2(n+g+2)).
```

Even entanglement with untouched wires changes no output statistics. The same entropy argument excludes all but an exponentially small fraction of tables at $`g=\lfloor c' N/\log_2 N\rfloor`$ for sufficiently small $`c'`$.

Fix a table outside both exceptional sets. At every stage, after averaging over earlier inputs if necessary, the device has just another admissible initial state. It must pay both one-stage costs again. Summing proves the lower bounds without a union bound over stages or stream lengths.

## A matching circuit

Split the address into a row and a column of nearly equal bit length. Compute both one-hot indicator vectors into clean wires. A binary tree of prefix indicators needs constant work per edge, using a Toffoli for the child with next bit 1 and XOR for its sibling. Both trees together cost $`O(\sqrt N)`$ gates and scratch bits.

Use CNOTs to map the column indicator into a fresh vector of the corresponding table entries, one per row. AND each entry with its row indicator into the target by a Toffoli, then reverse the linear map and the trees. Exactly one row contributes. This is the familiar square-root [lookup tradeoff](https://arxiv.org/abs/1812.00954) in a bilinear form. Each exact Toffoli costs a constant number of elementary and T gates.

To bound the total size, group the column indicators into blocks of $`b=\max(1,\lfloor n/4\rfloor)`$. For each block, generate all subset parities by extending the previous list one input bit at a time. XOR the selected parity into each row wire according to its fixed table coefficients, then undo the parity list. Each block costs $`O(2^b+\sqrt N)`$ CNOTs. There are $`O(\sqrt N/b)`$ blocks. This elementary version of [blocked linear synthesis](https://arxiv.org/abs/quant-ph/0302002) uses $`O(\sqrt N)`$ clean scratch qubits overall and gives $`O(N/\log_2 N)`$ total gates per answer. A classical compiler can scan the table once to form the block indices and reuse the same circuit at every stage.

[Bounded feedback](feedback.md) examines measured stages.
