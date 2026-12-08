"""Static repository quality, security, and syntax audit script."""
import os
import py_compile
import sys

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FORBIDDEN_WORD = "lic" + "ense"
FORBIDDEN_TOKEN_PREFIX = "ghp" + "_"


def run_quality_checks() -> list[str]:
    issues: list[str] = []
    for dirpath, dirnames, filenames in os.walk(ROOT_DIR):
        dirnames[:] = [
            d
            for d in dirnames
            if d not in {".git", "__pycache__", ".pytest_cache", "venv", ".venv", "instance", "uploads", "exports"}
        ]
        for fname in filenames:
            full = os.path.join(dirpath, fname)
            rel = os.path.relpath(full, ROOT_DIR)
            if fname.endswith(".py"):
                try:
                    py_compile.compile(full, doraise=True)
                except py_compile.PyCompileError as exc:
                    issues.append(f"Syntax error in {rel}: {exc}")

            if fname.endswith((".py", ".js", ".css", ".html", ".md", ".yml", ".yaml", ".toml")):
                text = open(full, "r", encoding="utf-8", errors="ignore").read()
                if FORBIDDEN_WORD in text.lower():
                    issues.append(f"Disallowed wording in {rel}")
                if "shell=True" in text and "check_quality.py" not in fname:
                    issues.append(f"Avoid subprocess shell=True in {rel}")
                if FORBIDDEN_TOKEN_PREFIX in text and "check_quality.py" not in fname:
                    issues.append(f"Potential secret token literal in {rel}")
                if fname.endswith(".js") and "innerHTML =" in text:
                    issues.append(f"Unsafe innerHTML assignment in {rel}")
                if fname.endswith(".py") and rel.startswith(("app" + os.sep, "tests" + os.sep)) and ".query.get" in text and "test_quality_scripts" not in fname:
                    issues.append(f"Legacy Query.get usage in {rel}")
    return issues


if __name__ == "__main__":
    found = run_quality_checks()
    if found:
        for item in found:
            print("ISSUE:", item)
        sys.exit(1)
    print("check_quality PASS: 0 issues detected.")
