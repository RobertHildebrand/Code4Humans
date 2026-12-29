"""Exercise the real CLI, an independent bound proof, and a deliberate failure."""

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parents[1] / "skills" / "code4humans" / "scripts"


def run(script, *args, data=None, expect_failure=False):
    result = subprocess.run([sys.executable, str(script), *map(str, args)],
                            input=data, text=True, capture_output=True, timeout=20)
    if expect_failure:
        if result.returncode != 1 or "cut removes the integer point" not in result.stderr:
            raise RuntimeError(f"Expected an integer witness against the bad cut. Got {result}")
        return result.stderr.strip()
    result.check_returncode()
    return result.stdout.strip()


def main():
    output = run(HERE / "two_cuts.py", "--json")
    print(output)
    print(run(TOOLS / "check_output.py", HERE / "expected.json", "-", data=output))
    print(run(HERE / "check.py", data=output))

    # Tighten x2 - x3 <= 0 to x2 - x3 <= -1 in memory only.
    corrupted = json.loads(output)
    corrupted[0]["cut"][2] -= 1
    rejection = run(HERE / "check.py", data=json.dumps(corrupted), expect_failure=True)
    print("PASS  negative control rejected as expected:", rejection)


if __name__ == "__main__":
    main()
