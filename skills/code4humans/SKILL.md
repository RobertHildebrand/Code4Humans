---
name: code4humans
description: Make mathematical research software readable and check preservation of computations. Use for a paper-to-code walkthrough, a documentation-only cleanup, or an audit of reported outputs. Keep algorithm changes and new experiments separate unless explicitly requested.
---

# Code4Humans

Start with one question that a reader of the paper could answer by running the code. Work backwards from the result to the inputs needed to see it. Aim for a reader who understands the mathematics but has never opened this repository.

## Establish what may change

Read project instructions, inspect the working tree and identify authoritative sources, recorded runs, dependencies, and files that launch work on import. Capture the full commit ID **before** editing. If a relevant file has local edits, preserve a byte-for-byte copy and compare against that copy as well. Keep frozen snapshots, inputs and historical outputs intact.

Choose the scope the user requested.

- **Read or audit.** Trace the computation without changing the repository. Identify the first point where a reader has to guess what an object represents.
- **Explain or document.** Keep executable statements, identifiers, defaults and numerical choices fixed. Separate new teaching examples from existing drivers. Flag bugs independently.
- **Refactor.** When authorized, first establish small input and output checks. Record intentional source differences. A passing fixture covers only those inputs.

## Make the path visible

1. Pick a small example with one consequential choice. Predict the result by hand before running it. Use the real routine when possible. Identify substitutes, supplied optima, cached data and toy implementations.
2. Write a short entry point with prerequisites, working directory, one command and a recognizable output. Explain what this run leaves out. Prefer a small executable demonstration over a tour of every directory.
3. Map each essential mathematical object to a symbol, shape, code identifier and function. State whether indices start at zero, whether arrays store rows or columns, and where arithmetic becomes approximate when these details matter.
4. At each hard step, explain what must remain true and why the next operation preserves it. In a loop distinguish fixed data from recomputed quantities. Separate a mathematical claim, an implementation choice and a measured observation.
5. Let readers vary one input. Give a prediction and a falsifiable check. For a notebook, restart and run in order when authorized. Keep expensive jobs opt-in and mark stored results.

## Check the right claim

Read [verification guidance](references/verification.md) when comparing source or results. Run only commands within the user's authorization. Record omitted work and its reason.

- For documentation edits, compare both versions using the bundled source checker if supported. Inspect diffs manually for changed build instructions, data or configuration. Never re-pin to make a mismatch disappear.
- For output checks, feed the actual executable's output to an independent check. Include a known bad case. Use a mathematical witness or independent tiny enumeration when possible. A fixture copied from the implementation needs an independent justification.
- For numerical programs, justify any tolerance in the units of each quantity. Preserve failed cases and timeouts. Record software versions, seeds, thread counts and preprocessing when comparing runs.

## Try it as a first reader

Read only the proposed entry point and attempt its command from the documented directory. Where did you first need hidden context? Can you explain a surprising output, change one choice, and tell which check should fail? Repair the smallest missing explanation. Use [the review sheet](references/reader.md) for a separate review. Do not call a self-review independent.

Finish with the worked example, changed paths, comparison baseline, checks actually run, failures or skips, and limits of the evidence. Keep publishing, installation and unrelated fixes within the user's requested scope.
