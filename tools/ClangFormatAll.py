# -*- coding: utf-8 -*-

"""
Recursively run clang-format on selected project directories.
Edit the hardcoded configuration below to control which directories and file
types are formatted.
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

# ---------------- Hardcoded Configuration ---------------- #

CLANG_FORMAT = "clang-format"

TARGET_DIRS = [
    "taskflow",
]

FILE_EXTENSIONS = {
    ".c",
    ".cc",
    ".cpp",
    ".cxx",
    ".h",
    ".hh",
    ".hpp",
    ".hxx",
}

EXCLUDE_DIRS = {
    ".git",
    ".vs",
    ".vscode",
    "build",
    "cmake-build-debug",
    "cmake-build-release",
    "out",
}

CLANG_FORMAT_ARGS = [
    "-i",
    "-style=file",
]

SCRIPT_PATH = Path(__file__).resolve()
PROJECT_ROOT = SCRIPT_PATH.parent.parent

def iterSourceFiles(target_dir: Path):
    """Yield source files under target_dir, skipping excluded directories."""
    for path in target_dir.rglob("*"):
        if any(part in EXCLUDE_DIRS for part in path.parts):
            continue
        if path.is_file() and path.suffix.lower() in FILE_EXTENSIONS:
            yield path


def collectSourceFiles():
    sourceFiles = []

    for targetDirName in TARGET_DIRS:
        targetDir = PROJECT_ROOT / targetDirName
        if not targetDir.exists():
            print(f"[WARN] Skip missing directory: {targetDir}", file=sys.stderr)
            continue
        if not targetDir.is_dir():
            print(f"[WARN] Skip non-directory target: {targetDir}", file=sys.stderr)
            continue
        sourceFiles.extend(iterSourceFiles(targetDir))

    return sorted(sourceFiles)


def runClangFormat(source_files, check_only: bool):
    commandArgs = CLANG_FORMAT_ARGS.copy()
    if check_only:
        commandArgs = [arg for arg in commandArgs if arg != "-i"]
        commandArgs.extend(["--dry-run", "--Werror"])

    for source_file in source_files:
        command = [CLANG_FORMAT, *commandArgs, str(source_file)]
        subprocess.run(command, cwd=PROJECT_ROOT, check=True)


def parseArgs():
    parser = argparse.ArgumentParser(description="Format hardcoded project directories with clang-format.")
    parser.add_argument("--dry-run", action="store_true", help="Only print files that would be formatted.")
    parser.add_argument("--check", action="store_true", help="Check formatting without modifying files.")
    return parser.parse_args()


def main():
    args = parseArgs()

    sourceFiles = collectSourceFiles()
    if not sourceFiles:
        print("No source files found.")
        return 0

    print(f"Project root: {PROJECT_ROOT}")
    print(f"Matched files: {len(sourceFiles)}")

    if args.dry_run:
        for source_file in sourceFiles:
            print(source_file.relative_to(PROJECT_ROOT))
        return 0

    if shutil.which(CLANG_FORMAT) is None:
        print(f"[ERROR] Cannot find '{CLANG_FORMAT}' in PATH.", file=sys.stderr)
        return 1

    try:
        runClangFormat(sourceFiles, args.check)
    except subprocess.CalledProcessError as error:
        print(f"[ERROR] clang-format failed with exit code {error.returncode}.", file=sys.stderr)
        return error.returncode

    if args.check:
        print("Formatting check passed.")
    else:
        print("Formatting completed.")

    return 0


if __name__ == "__main__":
    sys.exit(main())
