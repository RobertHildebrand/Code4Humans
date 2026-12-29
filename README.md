# Code4Humans

**Can a reader go from one equation in a paper to a result they can check?**

Code4Humans is a reusable agent skill and a set of small verification tools for mathematical research software. Start with one computation a reader can do by hand. Trace it through the program. Then give the reader a way to catch a wrong answer.

## Try it in a minute

From the repository root, with Python 3.10 or newer, run

```sh
python3 examples/dikin/two_cuts.py
python3 examples/dikin/verify_cli.py
```

The example needs only the Python standard library. No solver, network connection, or AI account is required.

**One vertex, two cuts.** A linear relaxation has value 6 and the best integer point has value 2. The same rounding rule gives different bounds depending on the row we choose.

![Two cuts on the same relaxation. The first closes the gap and the second leaves a bound of five halves.](examples/dikin/cuts.svg)

The three dark dots are all the integer points. Each cut keeps the green region. Which point in the right panel still beats the best integer point?

The second command inspects the real program's JSON, proves the two bounds and deliberately tightens the first cut by one. A successful run reports **1** and **7/8** for the fractions closed and rejects the altered cut with an integer counterexample.

| Reading path | Start here |
| --- | --- |
| Understand the example | [Work the two rows by hand](examples/dikin/README.md) |
| Change a multiplier | [Run the notebook](examples/dikin/walkthrough.ipynb) |
| Inspect the implementation | [Generate the cuts](examples/dikin/two_cuts.py) and [check them independently](examples/dikin/check.py) |
| Improve your own repository | [Read the skill](skills/code4humans/SKILL.md) and [review as a first reader](skills/code4humans/references/reader.md) |

## Apply it to your own code

Copy the entire [code4humans directory](skills/code4humans) into a supported skill location. For Codex, one option is `~/.codex/skills/code4humans`. For Claude Code, use `.claude/skills/code4humans` in the target project. Keep the scripts and references together. Start a new session and invoke `$code4humans` in Codex or `/code4humans` in Claude Code. Other agents can read the same instructions directly.

> Trace one example from the paper to the output. Record the first place you need information that appears only later. Improve comments and documentation while preserving executable statements. Give me a runnable demonstration, an independent check and a wrong answer that the check rejects. Report any change you could not verify.

This repository also contains a [Claude Code verification recipe](.claude/skills/verify/SKILL.md). Run `/verify` here to have Claude drive the Dikin example. The recipe is specific to this repository. Adapt the command and expected evidence for a different project. See [Anthropic's verification documentation](https://code.claude.com/docs/en/skills#run-and-verify-your-app). The command-line checks work independently of the model.

## Three different questions

| Question | Evidence | Limit |
| --- | --- | --- |
| Did a documentation edit change the program text that matters? | Compare Python syntax trees or expanded C++ tokens and syntax. | Source-level evidence under the chosen settings. Reflection, other build inputs and runtime behavior require separate checks. |
| Did the program emit what we expected? | Compare typed JSON, including intermediate quantities. | A mistaken reference can agree with a mistaken program. |
| Is the answer mathematically correct? | For this example, enumerate the integer points, bound the objective and exhibit a point attaining the bound. | This proof covers these two cuts on this one instance. |

### Run the checks yourself

```sh
TOOLS=skills/code4humans/scripts
D=examples/dikin
python3 "$TOOLS/check_source.py" --require-change pair "$D/before.py" "$D/after.py"
python3 "$TOOLS/check_source.py" --require-change pair "$D/before.cpp" "$D/after.cpp"
python3 "$D/two_cuts.py" --json | python3 "$TOOLS/check_output.py" "$D/expected.json" -
python3 -m unittest discover -s tests -v
```

C++ comparisons require `clang++`. The test suite skips those cases when Clang is unavailable. The [verification guide](skills/code4humans/references/verification.md) covers pinned Git revisions, tolerances and limitations. The tools never import the code under source comparison. The example and tests do run the explicitly named demonstration programs.

## Design and attribution

The three reading paths draw inspiration from [Matteo Fischetti's Proof4Humans](https://github.com/mfischetti-arch/Proof4Humans). This project adapts the idea to research software. The worked example is an independent teaching implementation of the two-row calculation in Section 2 of Robert Hildebrand's *Objective-Focused Geometry for Lattice Reformulation Cuts*. It illustrates how row choice matters. It does not reproduce the paper's benchmarks or implement its full centering algorithm.

[MIT license](LICENSE) · Contributions of small, independently checkable examples are welcome. Include a hand prediction, the actual program output, a negative control and an explicit statement of scope.
