# Sharp score limits under fixed group quotas

This note concerns a finite audit of two predictors on the same sampled rows. The inputs to the main probability calculation are four integers per group. A row contributes $+1$ if only the first predictor is right, $-1$ if only the second is right and $0$ in either agreement case. The sampled sum is denoted by $S$. The comparison and the sample frame are fixed.

Each group $i$ contains $n_i$ rows and supplies exactly $q_i$ distinct rows in every realization. A design is any probability distribution on these selections. Unless otherwise specified each row in group $i$ has inclusion probability $q_i/n_i$. Dependence can occur both inside a group and across groups. The bounds describe what can be inferred from these restrictions alone. A designer can in principle use the entire vector of fixed scores. The extremal laws are therefore retrospective sensitivity checks.

We give four statements.

1. A proposed lower bound on the realized score is feasible at prescribed first-order inclusion probabilities precisely when a mean condition and a two-state parity test both hold.
2. The maximum probability of $S\ge t$ for any integer threshold has an exact algorithm with $O(g\log(g+1))$ arithmetic operations on the grouped counts, for $g$ groups. A different supporting-line search gives the same result. The maximum expected excess above a threshold only needs the mean part of the test.
3. For arbitrary prescribed inclusion probabilities consistent with the quotas, a single design minimizes every convex function of the score in expectation. It uses at most three consecutive integer totals. This existence result in the least dispersive direction has no general counterpart in the greatest direction.
4. With unequal first-order probabilities the tail test can still use a single vector, obtained by clipping within each score type. For rational input this yields another exact algorithm.

## 1. A parity test for deterministic support

Index rows by $j$. Write $y_j\in\{0,1\}$ for realized inclusion and $x_j=\mathbb E y_j$. For now the probabilities can differ within a group. Assume $0\le x_j\le 1$ and each group's probabilities sum to its quota. Write $d=\mathbb E S$.

For every set $D$ of groups form the boundary set $J_D$ of neutral rows in $D$ and nonneutral rows outside $D$. Write $q(D)=\sum_{i\in D}q_i$. For $F\subseteq J_D$ set

$$
c(D,F;x)=\sum_{j\in J_D\setminus F}x_j + \sum_{j\in F}(1-x_j).
$$

For an integer $t$, let $\phi_t$ be the minimum of this cost over pairs $(D,F)$ such that $t+q(D)+|F|$ is odd. It depends only on the parity of $t$ and the inclusion probabilities. We assume at least one row, so both parities are available.

**Theorem 1.** Some design with these inclusion probabilities has $S\ge t$ almost surely if and only if

$$
d-t\ge0,\qquad d-t+\phi_t\ge1.
$$

**Necessity.** Let $Y$ be the selected rows. Modulo two, the signed score counts selected nonneutral rows. Thus

$$
S\equiv q(D)+|Y\cap J_D|\pmod 2.
$$

Whenever $t+q(D)+|F|$ is odd, the integer

$$
S-t+|(Y\cap J_D)\mathbin{\triangle}F|
$$

is odd. A nonnegative odd integer is at least one. Take expectations and minimize. Replacing $S-t$ by $|S-t|$ also proves a useful unconditional inequality

$$
\mathbb E|S-t|\ \ge\ 1-\phi_t.
$$

For adjacent thresholds the two costs satisfy $\phi_t+\phi_{t+1}\ge1$. To see this, take any witnesses of opposite parity. Some group must give different local parity bits. If they use the same side of that group, their chosen binary patterns differ on a row and cost at least one in total. Otherwise their boundary rows partition the whole group, and the combined binary count has the wrong parity for its quota. Its distance to the total prescribed inclusion mass is at least one. Summing over groups proves the inequality.

### Matching reduction

Use the standard description of the unit-capacity $b$-matching polytope by vertex-degree bounds, edge bounds and blossom inequalities, as stated in [Letchford and Theis, equation (4)](https://www.lancaster.ac.uk/staff/letchfoa/articles/2008-bmatching.pdf#page=1). For a graph with vertex capacities $b_v$ and edge values $u_e\in[0,1]$, define the slack at each vertex as $b_v$ minus its fractional degree. An equivalent blossom test is

$$
\sum_{v\in U}\mathrm{slack}_v+
\sum_{e\in\delta(U)\setminus F} u_e+
\sum_{e\in F}(1-u_e)\ge1
\quad\text{when } b(U)+|F|\text{ is odd}.
$$

Here $F$ is a subset of the edges crossing $U$. The equivalence follows by summing degrees over $U$. A vector passing every test belongs to the convex hull of integral matchings with those capacities. Every vertex saturated at the fractional vector must remain saturated in every integral matching of positive mixture weight.

Construct a group vertex of capacity $q_i$ for each field, and a terminal $H$. Each positive row has its own three-edge path from its group to $H$ with values $(x_j,1-x_j,x_j)$. Each negative row has a two-edge path with values $(x_j,1-x_j)$. Interior vertices have capacity one. Each neutral row is an edge of value $x_j$ to a private leaf of capacity one. All internal and group vertices are saturated. Let $N_-$ count all negative rows. The sum entering $H$ from real rows is $N_-+d$. The construction also applies with extra terminal edges to private leaves. Their values and the capacity of $H$ will be specified separately.

It suffices to check cuts containing $H$, with all internal path vertices on its side and all leaves outside. Here are the details.

- A leaf in $U$ with its neighbor inside can be moved outside with the newly crossing edge included in $F$. This preserves cost and parity. With its neighbor outside, a crossing edge omitted from $F$ already contributes one together with leaf slack. Otherwise remove both leaf and crossing edge from the chosen sets without increasing the cost.
- To move each internal capacity-one subdivision vertex to the terminal side, process paths from the terminal toward the group. When its neighbors are on opposite sides, moving it exchanges a crossing edge with a complementary one. Toggle membership in $F$ to preserve both parity and cost. With both neighbors on the terminal side, the two crossing values sum to one. If an even number are in $F$, the test is automatic. If odd, remove both crossings by moving the vertex, preserving parity and weakly lowering cost.
- With $H$ outside in the reduced cut, all crossing edges are the first edges of the rows in the included groups. Their values sum to $q(D)$. A binary pattern of the wrong parity has distance at least one to those values.

For a reduced cut containing $H$, the real crossing edges have the original values $x_j$ on exactly $J_D$. The internal vertices on negative paths contribute $N_-$ to the capacity parity and positive paths contribute an even number.

### Sufficiency of Theorem 1

Set $\delta=d-t\ge0$. Choose any integer $L\ge\max(2,2\delta)$. Give $H$ capacity $N_-+t+L$ and add $L$ private leaf edges of value $1-\delta/L$. This saturates $H$. In an integral matching the $L$ edges contribute at most $L$, so the real score must be at least $t$.

In a reduced blossom test, placing all dummy edges in $F$ costs $\delta$. The remaining odd condition becomes $t+q(D)+|F\cap J_D|$ odd, exactly the one in Theorem 1. Omitting any number $a\ge1$ of dummy edges costs $\delta+a(1-2\delta/L)\ge1$. Every test passes. Decompose the fractional vector into integral matchings and project each path to its first edge to obtain the required law. This proves sufficiency.

The matching reduction supplies existence. Computing the minimum parity distance does not require constructing the graph. For a boundary list of probabilities, round every entry to its nearer endpoint. To obtain the opposite binary-count parity, change the least costly single rounding, at expense $\min_j |1-2x_j|$. An empty boundary only allows the empty pattern. For each group retain the two cheapest local costs, including the parity contribution of $q_i$ when the group is in $D$. Combine groups by keeping two possible accumulated parities. This is linear in the number of rows, or in the number of groups when probabilities are constant within a group.

## 2. Exact tail probabilities

In this section every row of a group has the same prescribed inclusion probability $\pi_i=q_i/n_i$. Consider an event $E$ of probability $p$ on which the score must be at least $t$. Other outcomes are unrestricted. Permuting rows of the same group and score preserves the problem, so the witness can be symmetrized within each of the three types in each group.

Let $z_j=\Pr(j\ \text{is selected}, E)$. Conditional and complementary feasibility require

$$
\ell_i=\max(0,\pi_i+p-1)\le z_j\le u_i=\min(\pi_i,p),\quad
\sum_{j\in i} z_j=pq_i.
$$

At $p>0$ the conditional inclusion vector is $x=z/p$. At $p<1$ the complement vector is $(\pi-z)/(1-p)$. The latter needs only the box and sum constraints, since the polytope of vectors between zero and one summing to an integer is the convex hull of fixed-size subsets. Indeed a vertex with two fractional coordinates can be perturbed and a single fractional coordinate contradicts integrality of the sum. The edge cases $p=0,1$ omit a conditional law of mass zero.

For one group write $g,b,c$ for the counts of positive, negative and neutral rows, $n=g+b+c$ and $q$ for its quota. Fill the event mass of the positive rows as high as possible and that of the negative rows as low as possible. The attainable totals are

$$
P=\min\{g u,pq-(n-g)\ell\},\qquad
M=\max\{b\ell,pq-(n-b)u\},\qquad
Z=pq-P-M .
$$

To obtain these three totals start each row at $\ell$ and distribute the remaining mass up to $u$ in the order positive, neutral, negative. Spread a category's total evenly over its rows. The formula is jointly feasible. The corresponding fact for arbitrary category bounds is checked in `FieldAudit.favorable`.

**Why one greedy vector suffices.** The expected score on the event multiplied by $p$ is $\sum_i(P_i-M_i)$. Every parity inequality from Theorem 1, after multiplying by $p$, has this same score contribution plus an affine distance to a binary boundary pattern. Increasing positive mass and decreasing negative mass by a total amount $h$ increases the score by exactly $h$. In a group inside $D$, only neutral rows enter the distance, and their total change in absolute value is at most $h$ under symmetrization. Outside $D$ the boundary consists of the two signed types, whose summed absolute change is exactly $h$. Thus the distance cannot fall by more than the score rises. Every inequality can only improve. This is the step that permits the search over a single event probability.

Write $B(p)=\sum_i(P_i-M_i)$ and $\Phi_t(p)=p\phi_t(z/p)$ for the greedy vector. Use zero at $p=0$.

**Theorem 2.** The largest attainable probability of $S\ge t$ is the greatest $p\in[0,1]$ satisfying

$$
B(p)-tp\ge0,\qquad B(p)+\Phi_t(p)-(t+1)p\ge0 .
$$

**Proof.** Any law attaining probability at least $p$ has an event of mass $p$ on which the score is at least $t$, by thinning with an auxiliary coin if necessary. Its symmetrized event masses satisfy the box bounds. Greedy improvement and Theorem 1 imply both inequalities. Conversely, whenever both hold, Theorem 1 supplies a conditional law supported on successful scores. Sample it with probability $p$ and the complementary quota law otherwise. This achieves success probability at least $p$ while preserving every prescribed inclusion probability. Compactness of the finite probability simplex gives attainment. The feasible probabilities form an interval containing zero.

Reflect all row scores to obtain the opposite tail. For example, the smallest strict win probability is one minus the greatest probability of $-S\ge0$. The individual endpoint optimizers need not coincide.

### An exact algorithm with a group-count guarantee

For the proof let $G$ be the number of groups. The input consists of $(g_i,b_i,c_i,q_i)$ for each group. We count exact arithmetic operations and comparisons. The bit lengths depend on the integer counts, in particular on the common denominators. Computing the input from raw records is outside this bound.

Both $P$ and $-M$ are lower envelopes of at most four affine functions of $p$, by expanding the two minima or maxima defining $\ell,u$. For a category of $a>0$ boundary rows with common scaled mass $z$ per row and $f$ ones in its boundary pattern, its scaled cost is

$$
(a-2f)z+fp .
$$

For fixed count parity the minimum is attained at an endpoint. Only $f\in\{0,1,a-1,a\}\cap[0,a]$ need be considered. An empty category contributes zero.

For each group form the raw score function $R=P-M$ and two functions $H_0,H_1$. Here $H_e$ is the minimum **score plus boundary cost** for local parity bit $e$. When the group is inside $D$, set $\lambda=1-2f/c$ for the neutral category. The expression is

$$
(1-\lambda)P+(1+\lambda)(-M)+(\lambda q+f)p.
$$

The parity bit is $(q+f)\bmod2$. When the group is outside $D$, use counts $f_+,f_-$ and the corresponding coefficients $\lambda_+,\lambda_-$. The expression becomes

$$
(1+\lambda_+)P+(1-\lambda_-)(-M)+(f_++f_-)p.
$$

The bit is $(f_++f_-)\bmod2$. Use $\lambda=0$ for an empty category. The associated category mass is identically zero. All coefficients on $P,-M$ are nonnegative, so every candidate is itself the lower envelope of a bounded number of affine functions. The number of candidates per group is bounded independently of pixel counts. Thus $R$, $H_0$, $H_1$ and $\min(H_0,H_1)$ each have only a bounded number of breakpoints.

Collect and sort the union of these breakpoints over all groups, including 0 and 1. This takes $O(G\log(G+1))$ operations. At a proposed $p$, the raw inequality and the two-state parity recurrence take $O(G)$ operations. Binary search finds adjacent feasible and infeasible knots, unless 1 is feasible.

On their open interval, all four functions per group are affine. Pick the cheaper parity for each group. Its identity can be held fixed throughout the interval, using either consistently for identical lines. If the chosen total parity satisfies the requirement, the sum is already minimal. Otherwise switch just one bit at the smallest increase in cost. Each increase is nonnegative and changing an odd number of bits cannot improve upon the cheapest single one. Thus the parity test on this interval is equivalent to at most $G$ affine inequalities. Their coefficients follow by one sum and at most $G$ single substitutions. The raw inequality requires one more line. All extend continuously to the endpoints. Intersect their feasible intervals to obtain the exact answer in another $O(G)$ operations. Space is $O(G)$ arithmetic words.

The implementation in [sweep.py](sweep.py) constructs the lower envelopes using slopes and rational intersections. A second implementation in [risk.py](risk.py) begins at $p=1$, first enforcing the raw test, then the parity test. At a violated constraint it takes an active affine upper bound for the concave constraint function and moves to its zero. The active slope is negative since the line is nonnegative at zero and negative at the current point. The line rules out every larger value. Only finitely many lines are possible and each step strictly decreases $p$, so this method also terminates exactly. No floating point LP is used to compute these probabilities.

### Maximum expected adverse magnitude

For every real threshold $t$,

$$
\sup \mathbb E[(S-t)_+]=\max_{0\le p\le1}\{B(p)-tp\}.
$$

For any law, taking $E=\{S>t\}$ gives an upper bound by the box calculation. For the reverse direction take the conditional and complementary quota laws for the greedy event masses, imposing no score-support requirement. They realize $\mathbb E[(S-t)\mathbf{1}_E]=B(p)-tp$, which cannot exceed the expected positive part. This proves the equality. The maximum of the concave piecewise-linear objective is attained at some breakpoint or endpoint. The implementation uses exact intersections of supporting lines. Reflecting the score gives the maximum expected negative part. The two maxima at threshold zero differ by the known mean.

## 3. The least dispersed design

Return to arbitrary inclusion probabilities $x$ consistent with the quotas. The parity test identifies a single design attaining **all** convex minima. Define $k=\lfloor d\rfloor$ and $\theta=d-k$.

**Theorem 3.** If $\phi_k\ge1-\theta$ and $\phi_{k+1}\ge\theta$, the law with masses $1-\theta,\theta$ at $k,k+1$ is attainable. Otherwise exactly one inequality fails. Let $t$ be the index of that failed inequality, $\delta=d-t$, and $r=1-\phi_t$. Then $|\delta|<r\le1$. The following law is attainable.

| Score | $t-1$ | $t$ | $t+1$ |
|---|---:|---:|---:|
| Probability | $(r-\delta)/2$ | $1-r$ | $(r+\delta)/2$ |

In either case the displayed score law simultaneously minimizes the expectation of every convex function on the score range.

**Proof of attainability.** In the first case give the terminal in the matching construction capacity $N_-+k+1$ and one extra leaf edge of value $1-\theta$. Including that edge in a reduced boundary pattern costs $\theta$ and leaves parity condition $\phi_k$. Excluding it costs $1-\theta$ and leaves $\phi_{k+1}$. The two tests are exactly the assumed inequalities. Every integral decomposition therefore has scores in $\{k,k+1\}$, with masses fixed by the mean.

In the second case $\phi_k+\phi_{k+1}\ge1$ prevents both failures. Let $p_+=(r+\delta)/2$, $p_-=(r-\delta)/2$. Give the terminal capacity $N_-+t+1$ and two extra leaf edges of values $1-p_+$ and $p_-$. Their sum saturates the terminal. Including just the first edge in the pattern costs $r$ and leaves $\phi_t$. Including just the second costs $2-r$. Including both or neither costs $1+\delta$ or $1-\delta$, with the opposite parity. Those costs suffice since $\phi_{t+1}\ge 1-\phi_t=r>|\delta|$. The decomposition exists.

Writing $H_1,H_2$ for the integral dummy edge indicators gives $S=t+1-H_1-H_2$. Hence $\mathbb E|S-t|\le \mathbb E(1-H_1+H_2)=r$. Necessity in Theorem 1 already gave $\mathbb E|S-t|\ge 1-\phi_t=r$. Thus equality holds. The support, mean and expected absolute distance determine precisely the three masses in the table.

**Proof of convex minimality.** For a fixed mean, it suffices to minimize $\mathbb E[(S-j)_+]$ at every integer $j$. Every convex function restricted to a finite integer interval is an affine function plus a nonnegative combination of these hinges, by successive slope differences. A two-point adjacent law attains the Jensen lower bound at every such hinge. In the three-point case the same reasoning works for $j\ne t$. At $j=t$, use $2(S-t)_+=S-t+|S-t|$ and equality in the lower bound above.

The least law can be computed in time linear in the row count, or the group count for equal inclusion within each group. All arguments condition on the population of scores. Knowing the law of the optimal total does not provide an outcome-blind field protocol.

**A greatest law need not exist.** Take one group of five rows with scores $+1,+1,0,-1,-1$ and quota two. Each row has inclusion probability $2/5$. Maximizing $\mathbb E[(S-1)_+]$ means selecting the two positives together with probability $2/5$. This is attainable by allocating $1/5$ to each pair among the other three rows. Reflect the design for $\mathbb E[(-S-1)_+]$. Simultaneously attaining both bounds exhausts all four signed inclusion probabilities in mass $4/5$. The remaining $1/5$ would require selecting two distinct neutral rows, which is impossible. The least law here has masses $1/5,3/5,1/5$ at $-1,0,1$.

[balancing.py](balancing.py) implements both equal and unequal inclusion checks. [tiny.py](tiny.py) tests the hinge minima against all vertices on small populations. See [verification details](CHECKS.md) for the larger finite comparisons.

## 4. Unequal inclusion within a group

This extension follows the two-panel experiment. Consider prescribed probabilities $\pi_j$, possibly unequal within groups, satisfying $0\le\pi_j\le1$ and $\sum_{j\in i}\pi_j=q_i$. Unequal inclusion can arise if some pixels have additional access constraints. Again the event $E$ is only a device for characterizing feasible laws.

**Theorem 4.** The two inequalities of Theorem 2 are still necessary and sufficient for feasibility at mass $p$, with $B$ and $\Phi_t$ evaluated at the following vector. Use row bounds $\ell_j=\max(0,\pi_j+p-1)$ and $u_j=\min(\pi_j,p)$. Set all masses to their lower bounds. Within each group distribute the remaining $pq_i-\sum_{j\in i}\ell_j$ in decreasing order of row score, up to the upper bounds. At a partially filled score type choose its masses by clipping one common level $\lambda$ to each interval.

$$
z_j=\min(u_j,\max(\ell_j,\lambda)).
$$

Choose $\lambda$ to give the required total for the type. A suitable level exists because the sum varies continuously between the sums of lower and upper bounds. Every such level produces the same clipped vector.

**Proof.** At fixed positive $p$, transfer mass $a$ from any lower-scoring row to any higher-scoring row within the same group, preserving the box constraints. If the score rises by $a$, the two rows have different neutrality so only one lies on any given boundary $J_D$. Every scaled boundary cost falls by at most $a$. If the score rises by $2a$, the corresponding bound is $2a$. This preserves every scaled inequality in Theorem 1. Such transfers achieve the greedy totals by type.

Now the score stays fixed. Among rows of a single type in one group, transfer excess above the proposed clipped vector to mass deficits below that vector, stopping whenever one excess or deficit vanishes. The target of a donor is at least $\lambda$, since a target equal to a strict upper clip cannot have excess. For a recipient it is at most $\lambda$. Neither entry crosses the other. Such a two-coordinate change is a convex combination of leaving the two coordinates unchanged and exchanging them. The minimum scaled boundary cost is concave as a minimum of affine functions, and symmetric within the type because permutations simply relabel the binary patterns. Hence it cannot decrease. The exchanged vector itself need not respect the row-specific boxes. Symmetry is used only to evaluate the cost function, and the new convex combination does respect the boxes. After finitely many transfers we have the claimed vector. The rest is the conditional and complementary construction of Theorem 2.

**The within-type choice matters.** Select two out of four rows. Scores are $+1,-1,0,0$ with inclusion probabilities $1/4,3/4,1/2,1/2$. At proposed probability $1/2$ of $S\ge0$, the two signed rows each have conditional mass $1/2$. Arbitrarily taking the first neutral always and the second never forces exactly one signed row in the event. A negative score then has conditional probability $1/2$. Clipping instead yields conditional probabilities $1/2$ on all four rows. Select the signed pair or the neutral pair with equal probability in the event. On its complement take the negative row and one uniformly random neutral. This reaches the upper bound $1/2$ since $\mathbb E S=-1/2$ and $S\ge-1$.

**Exact computation.** For rational probabilities let $D$ be a common denominator and $N$ the total number of rows. An optimizer is attained at a vertex of the finite design polytope. Its constraints comprise a normalization and $N$ binary marginal rows on columns representing quota-feasible samples. A support at a vertex has linearly independent columns. Select a nonsingular square minor of size at most $N+1$. Cramer's rule gives a common denominator at most $M=D(N+1)!$ for all probabilities at the vertex, using the determinant expansion. The optimal event mass shares this bound. Distinct rationals of denominator at most $M$ are separated by at least $1/M^2$. After excluding the endpoint one when infeasible, exact bisection to an interval of width below $1/M^2$ and nearest bounded-denominator reconstruction at its midpoint recover the answer uniquely.

[unequal.py](unequal.py) computes the level by sorting the interval endpoints and sweeping their slopes. Each decision takes $O(N\log(N+1))$ arithmetic operations, using the two-parity recurrence on the resulting row vector. The number of decisions is $O(\log(D+1)+N\log(N+1))$. The implementation clears common denominators and uses the least common multiple of possible numbers of active rows for clipping. Its integer bit lengths are polynomial in the listed input size. For the grouped experiments it is substantially more economical to use Theorem 2. The unequal-rate tests use synthetic populations exclusively.
