# First-reader review

Give the reviewer the repository and this sheet. Withhold the author's walkthrough of the solution. Record the first obstacle before reading ahead.

| Task | Evidence to return |
| --- | --- |
| Locate the smallest computation | The command, required packages, expected runtime scale, and whether it writes files |
| Follow one quantity from input to output | The equation, its code name, its units or shape, and where it changes |
| Predict a result before running | One hand calculation and the first disagreement, if any |
| Perturb one input | A prediction, observation, and explanation of the change |
| Challenge the check | One wrong output that the checker should reject and one assertion it cannot establish |

For each obstacle quote the shortest confusing line and identify the exact missing fact. Suggest a replacement or a worked value. A reader who has to open a large experiment driver to infer the meaning of a flag has found a documentation problem.

## Reporting a reproduction

Record the paper claim, code revision, input identity, environment, command, status and result. Explain separately how to **read a stored result**, **recompute a statistic from records**, and **rerun the underlying experiment**. State which of these you did. Cite the table and the population used for its denominator. A tiny example can explain a cut without supporting a claim about average performance.
