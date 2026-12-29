# One vertex, two cuts

Which integer form would you round at the optimal vertex, $x_2-x_3$ or $x_3$? Start with a calculation from Section 2 of Robert Hildebrand's *Objective-Focused Geometry for Lattice Reformulation Cuts*.

$$
\begin{aligned}
\max\quad & 5x_2-3x_3\\
\text{subject to}\quad & x_1+x_2+x_3=6,\\
& x_2+3x_3\leq 4,\\
& 2x_2-3x_3\leq 1,\\
& x\in\mathbb{Z}_{\geq0}^3.
\end{aligned}
$$

We can eliminate $x_1$ because the equality determines it. Adding the first inequality to twice the second gives an upper bound of 6. Both are tight at $(32/9,5/3,7/9)$, so this point is optimal for the relaxation. The integer points are $(6,0,0)$, $(5,0,1)$ and $(4,1,1)$. The last has value 2, the best of the three.

![The retained region is green. Both cuts remove the LP vertex, but the right cut leaves a better fractional point.](cuts.svg)

## Read the row before rounding

Write $s_1=4-x_2-3x_3$ and $s_2=1-2x_2+3x_3$. The two slacks measure how far we have moved from the tight rows. They are nonnegative at feasible points and integral at integer points. Adding the equations gives $3x_2=5-s_1-s_2$. Substitute back to find $9x_3=7-2s_1+s_2$. The two candidate rows are

$$
\begin{aligned}
x_2-x_3+\tfrac19s_1+\tfrac49s_2&=\tfrac89,\\
x_3+\tfrac29s_1-\tfrac19s_2&=\tfrac79.
\end{aligned}
$$

In the [Python implementation](two_cuts.py), `tableau(a,b)` computes these rows for the form $a x_2 + b x_3$. The code uses exact fractions throughout.

| Paper object | Python name | What to inspect |
| --- | --- | --- |
| Integer form | `form` | Two integers multiplying $x_2,x_3$ |
| Corner value and two slack coefficients | `beta`, `slopes` | Fractions in the order $s_1,s_2$ |
| GMI coefficients | `weights` | Two nonnegative numbers in the cut $g_1s_1+g_2s_2\geq1$ |
| Original-space inequality | `cut` | Three integers $[u,v,h]$ representing $u x_2+v x_3\leq h$ |

## Why the minus sign matters

Let $f$ be the fractional part of the right side. If $f=0$, skip the row. Otherwise let $t=r-\lfloor r\rfloor$ for each slope $r$. For an **integer slack** the Gomory mixed-integer coefficient is

$$
g(r,f)=
\begin{cases}
t/f & t\leq f,\\
(1-t)/(1-f) & t>f.
\end{cases}
$$

The second row has $r=-1/9$ and $f=7/9$. Its fractional part $t=8/9$ exceeds $f$, so the weight is $(1/9)/(2/9)=1/2$. Truncation toward zero would send the slope to the wrong branch. Continuous slacks require a different rule.

| Form | Weights | After substituting the two slacks |
| --- | --- | --- |
| $x_2-x_3$ | $1/8,\ 1/2$ | $x_2\leq x_3$ |
| $x_3$ | $2/7,\ 1/2$ | $2x_2-x_3\leq1$ |

## Prove the new bounds

**First cut.** Multiply $x_2-x_3\leq0$ by $9/2$ and add half the first original inequality. This gives $5x_2-3x_3\leq2$. The integer point $(4,1,1)$ attains 2.

**Second cut.** Multiply $2x_2-x_3\leq1$ by $5/2$ and add half of $-x_3\leq0$. The bound is $5/2$. The fractional point $(11/2,1/2,0)$ attains it. The fraction closed is $(6-5/2)/(6-2)=7/8$.

The [checker](check.py) reads the emitted cuts without importing the generator. It checks every feasible integer point and verifies these two upper and lower witnesses. The certificate uses the stated normalization, so even a positive rescaling requires adjusted multipliers. A separate [fixture](expected.json) records the intermediate fractions derived above.

## Try a change

From the repository root, run

```sh
python3 examples/dikin/verify_cli.py
```

The last check tightens the first cut to $x_2-x_3\leq-1$ in memory. The integer point $(6,0,0)$ violates it. This rejection is expected.

For the [notebook](walkthrough.ipynb), start Jupyter in this directory with a Python 3.10+ kernel. Restart and run all six code cells. Then try multipliers 2, 4 and 9 on $x_3$. Four recovers the first cut, while nine makes the right side integral. The example uses a supplied point, two hand-chosen forms and integer slacks. Neither a numerical LP solve nor an archived experiment is involved.

## What did the edit preserve?

Compare [the compact function](before.py) with [the documented function](after.py). The formula and branches are unchanged. The [C++ pair](after.cpp) demonstrates just the numerator when the slope and fractional right side share a denominator. Run the comparisons in the [project README](../../README.md).
