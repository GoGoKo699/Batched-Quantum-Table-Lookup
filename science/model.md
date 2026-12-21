# What changes when the addresses arrive together?

A simulation needs the same classical table at several positions in a quantum state. One option is to compile a lookup once and run it at each position. Could a compiler given all the address registers at once use fewer T gates, even when the positions are in superposition?

## One table, two tasks

A classical table $`f`$ contains one bit for each of $`N=2^n`$ addresses, with $`n\ge 2`$. A lookup is the unitary

```math
O_f |x,y\rangle=|x,y\oplus f(x)\rangle.
```

The address has $`n`$ qubits and the target is one qubit. Binary strings label the computational basis. XOR works on a target in either basis state and specifies the action on superpositions by linearity.

* **Batch.** Implement $`O_f^{\otimes K}`$ on all $`K`$ pairs. They may repeat addresses or share arbitrary entanglement with each other and an external reference. The compiler knows the table but never learns the addresses. The term “batch” refers to input availability. It places no bound on circuit depth.
* **Stream.** Each fresh pair arrives after the preceding answer has left. An answer must be usable immediately on its designated output wires. The device can retain arbitrary private quantum memory across stages. No future address is available early, even in encoded form.

An exact stream must work on every input. The dense converse needs only the following weaker test. Give the next stage a uniformly random independent basis address and a zero target. The error probability of the answer bit, averaged over that address and independent uniform earlier addresses, must be at most a fixed $`\delta\lt 1/2`$. An exact coherent stream passes this test.

## Resources

Use Clifford gates and T or its inverse, with arbitrary connectivity. Count each T or inverse T once. For total size, count elementary one- and two-qubit gates, including Clifford gates. The batch algorithm starts with clean work qubits and restores them exactly. Table-dependent instructions, including CNOTs, are compiled from explicit classical data. There is no memory oracle. We quote logical circuit costs only.

The basic stream uses unitary stages. For its lower bound even an unbounded, table-dependent initial state is free. An output read in the weaker test is external. Intermediate measurements and classical feedforward change the model and receive a [separate bound](feedback.md).

## The separation

For $`1\le K\le N`$, the following costs refer to a worst-case table. A tilde hides factors polynomial in $`n=\log_2 N`$.

| Task | T gates | Guarantee |
|---|---|---|
| [Batch](batch.md) | $`\widetilde O(\sqrt{NK})`$ | Exact, all tables |
| [Stream](streaming.md) | $`\Theta(K\sqrt N)`$ | Upper bound exact, lower bound survives error |

One hard table suffices at every stage and for every stream length. The proof limits how much of a stored state a low-T circuit can make relevant to **one fresh answer**.

For example, take $`K=\lfloor\sqrt N\rfloor`$. The batch uses at most $`\widetilde O(N^{3/4})`$ T gates. The hard stream needs order $`N`$. More generally, if $`K`$ grows as $`N^\alpha`$ for fixed $`0\lt\alpha\lt1`$, the batch exponent is $`(1+\alpha)/2`$. It is below both the independent-call exponent $`1/2+\alpha`$ and the exponent one of a full sorting pass.

This compares a construction with two baselines. There is no matching lower bound here on simultaneous lookup. The asymptotic comparison leaves open savings on a batch of two calls and practical hardware crossover sizes. A sequential algorithm whose next query depends on the last answer cannot automatically use the batch.

[Scientific guide](README.md) · [How one polynomial serves the batch](batch.md) · [Prior work](../references/README.md)
