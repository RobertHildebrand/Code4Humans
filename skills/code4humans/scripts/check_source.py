"""Compare Python syntax trees or Clang token streams without running either program."""

import argparse
import ast
import hashlib
from pathlib import Path
import re
import subprocess
import sys
import tempfile


def python_tree(source, label):
    """Ignore only actual docstrings and locations. Compile before normalizing."""
    compile(source, label, "exec", dont_inherit=True)
    tree = ast.parse(source, filename=label, type_comments=True)
    owners = (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)
    for node in ast.walk(tree):
        if isinstance(node, owners) and ast.get_docstring(node, clean=False) is not None:
            del node.body[0]
    return ast.dump(tree, include_attributes=False)


def command(args, **kwargs):
    result = subprocess.run(args, capture_output=True, timeout=60, **kwargs)
    if result.returncode:
        raise ValueError(result.stderr.decode(errors="replace")[:500] or "command failed")
    return result


def cpp_tokens(source, directory, clang, standard):
    """Use identical filenames for both runs. Only trusted standalone units are supported."""
    # Keep local headers relative to the working translation unit. These dependencies
    # are held fixed at comparison time and are outside the source comparison.
    with tempfile.TemporaryDirectory() as work:
        path = Path(work) / "unit.cpp"
        path.write_bytes(source)
        args = [clang, "-std=" + standard, "-iquote", str(directory.resolve()), "unit.cpp"]
        command([*args, "-fsyntax-only"], cwd=work)
        preprocessed = command([*args, "-E", "-P"], cwd=work).stdout
        pragmas = [line.strip() for line in preprocessed.splitlines()
                   if line.lstrip().startswith(b"#pragma")]
        result = command([*args, "-fsyntax-only", "-Xclang", "-dump-tokens"], cwd=work)
        tokens = []
        for line in result.stderr.splitlines():
            # Discard only Clang's spacing flags and source locations.
            match = re.fullmatch(rb"(\w+ '.*')\t.*\tLoc=<.*>", line)
            if not match:
                raise ValueError(f"unrecognized Clang token or diagnostic: {line[:100]!r}")
            tokens.append(match[1])
        if not tokens or not tokens[-1].startswith(b"eof "):
            raise ValueError("incomplete Clang token stream")
        return pragmas, tokens


def language(path):
    if path.suffix == ".py":
        return "Python"
    if path.suffix in {".cpp", ".cc", ".cxx"}:
        return "C++"
    raise ValueError(f"unsupported file: {path}")


def check(before, after, path, *, clang="clang++", standard="c++17"):
    if language(path) == "Python":
        a = python_tree(before, "baseline")
        b = python_tree(after, "candidate")
        if a != b:
            raise ValueError(f"{path}: Python AST changed outside docstrings")
        return "Python AST and compilation"
    old = cpp_tokens(before, path.parent, clang, standard)
    new = cpp_tokens(after, path.parent, clang, standard)
    if old[0] != new[0]:
        raise ValueError(f"{path}: preprocessed pragmas changed")
    if old[1] != new[1]:
        i = next(i for i, (a, b) in enumerate(zip(old[1], new[1])) if a != b)
        raise ValueError(f"{path}: token {i} changed from {old[1][i]!r} to {new[1][i]!r}")
    return f"Clang {standard} tokens, pragmas and syntax"


def git_pairs(commit, files):
    """Read original blobs from an immutable commit in the current repository."""
    if not re.fullmatch(r"[a-f0-9]{40}|[a-f0-9]{64}", commit):
        raise ValueError("supply the full pinned commit ID, never a moving branch or HEAD")
    if command(["git", "rev-parse", "--show-prefix"]).stdout.strip():
        raise ValueError("run from the repository root")
    git = ["git", "--no-replace-objects"]
    if command([*git, "cat-file", "-t", commit]).stdout.strip() != b"commit":
        raise ValueError("baseline is not a commit")
    print("Baseline", commit)
    for path in files:
        if path.is_absolute() or ".." in path.parts or path.resolve() != Path.cwd() / path:
            raise ValueError(f"expected a relative path without symlinks: {path}")
        baseline = command([*git, "cat-file", "blob", f"{commit}:{path.as_posix()}"]).stdout
        yield baseline, path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--clang", default="clang++")
    parser.add_argument("--standard", choices=("c++17", "c++20", "c++23"), default="c++17")
    parser.add_argument("--require-change", action="store_true", help="fail if all bytes match")
    modes = parser.add_subparsers(required=True, dest="mode")
    pair = modes.add_parser("pair", help="compare two exported files")
    pair.add_argument("before", type=Path)
    pair.add_argument("after", type=Path)
    git = modes.add_parser("git", help="compare named working files with a pinned Git commit")
    git.add_argument("commit")
    git.add_argument("files", type=Path, nargs="+")
    args = parser.parse_args()
    try:
        if args.mode == "pair":
            if args.before.samefile(args.after):
                raise ValueError("same file supplied twice")
            if language(args.before) != language(args.after):
                raise ValueError("languages differ")
            pairs = [(args.before.read_bytes(), args.after)]
        else:
            pairs = git_pairs(args.commit, args.files)
        changed = 0
        for before, path in pairs:
            after = path.read_bytes()
            description = check(before, after, path, clang=args.clang, standard=args.standard)
            changed += int(before != after)
            print(f"PASS  {path}  {description}  ({'edited' if before != after else 'identical bytes'})")
            print("  baseline sha256 ", hashlib.sha256(before).hexdigest())
            print("  candidate sha256", hashlib.sha256(after).hexdigest())
        if args.require_change and not changed:
            raise ValueError("no byte changes in the selected files")
    except (OSError, ValueError, SyntaxError, subprocess.TimeoutExpired) as error:
        sys.exit(f"FAIL: {error}")


if __name__ == "__main__":
    main()
