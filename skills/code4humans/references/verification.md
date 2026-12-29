# What the checks establish

Set `TOOLS` to the absolute path of the installed skill's `scripts` directory. Python 3.10 or newer suffices. C++ checks also require Clang. Use trusted, reasonably sized inputs. These tools do not provide a sandbox.

## Preserve a source baseline

From the target repository root, before any edits, capture the full ID and record it in the review. Keep a copy of any dirty input. After editing, compare the stated paths.

```sh
BASE=$(git rev-parse HEAD)
# Make the proposed documentation edits now. Keep the original BASE.
python3 "$TOOLS/check_source.py" --require-change git "$BASE" src/cuts.py src/ratio.cpp
```

Use the recorded literal ID in subsequent runs or CI. A freshly computed HEAD after a merge can compare a file to itself. The tool refuses branch names and abbreviated IDs. The optional flag rejects a set with no byte changes. Review the changed-file list separately. Files outside the command are unchecked.

For exported files use `python3 "$TOOLS/check_source.py" pair before.py after.py`. Record the two printed SHA-256 digests. A digest identifies bytes. It does not tell you who produced them.

**Python.** Compile both inputs without importing them. Compare ASTs after stripping only the leading string docstring of a module, class, function or async function. Type comments are parsed. This check can reject cosmetic edits involving type ignores. It cannot cover behavior based on docstrings, source text, encoding comments, line numbers, stack inspection, or code outside the selected files. Tools that consume comments need their own checks.

**C++.** Compile for syntax and compare Clang's expanded token kinds and spellings plus emitted pragmas. Use `--standard c++20` or `--clang /path/to/clang++` before the subcommand if needed. Both inputs use a temporary name and the candidate directory for quoted includes. This is for simple translation units under the same headers and flags. Diagnostics or unknown token formats may fail the check. It does not preserve a historical include tree, build flags, source locations, binary identity, floating point behavior, or compiler extensions. Check those with the actual build and output tests. Do not use this on an untrusted source tree.

## Compare observable results

```sh
python3 "$TOOLS/check_output.py" expected.json actual.json
python3 "$TOOLS/check_output.py" reference.json measured.json --atol 1e-10 --rtol 1e-8
```

Use `-` for actual JSON on standard input. The second command illustrates syntax only. Choose tolerances from the problem. Numeric decimals are parsed in base ten. Integers, strings, booleans and null require exact types and values. Object order is irrelevant, list order matters, and duplicate keys and nonfinite literals are rejected. For two decimals the test is

`abs(x - y) <= max(atol, rtol * max(abs(x), abs(y)))`.

Use distinct comparisons for quantities with different units. If many optimal solutions exist, check feasibility and objective value rather than one serialized vector. A reported optimum requires evidence ruling out a better feasible solution. A solver status alone does not supply an exact certificate.

## Test the test

Run a known-good case. In a temporary copy perturb one important field and require failure for the expected reason. An exception from a missing dependency does not count. A matched file, a verified witness and a successful new benchmark support different claims. Report them separately.
