---
name: verify
description: Run the Code4Humans two-cut CLI, check its actual output, and demonstrate a rejected cut.
disable-model-invocation: true
allowed-tools: Bash(python3 examples/dikin/verify_cli.py)
---

From the root of this repository, run `python3 examples/dikin/verify_cli.py`. It launches the real CLI, pipes the emitted JSON into a field comparison and a separate mathematical checker, and sends the checker a deliberately invalid inequality. It creates no result files. Do not install dependencies or use a solver.

Read the printed derivations. Recompute the fractional part of the second row's negative slope by subtracting its floor. Check the second GMI weight using the displayed right side. Explain which original feasible point disproves the altered inequality and why. Give the observed exit status, two bounds and fractions closed. Distinguish the expected failure from a failure of the command itself. If the command did not run, say so. Do not infer success from the source, a README, or earlier tests. Only the two fixed rows are covered. Leave all files unchanged.
