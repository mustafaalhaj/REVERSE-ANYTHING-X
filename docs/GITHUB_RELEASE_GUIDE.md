# REVERSE ANYTHING X — Release Guide

## Canonical metadata

- **Project:** REVERSE ANYTHING X
- **Repository:** https://github.com/mustafaalhaj/REVERSE-ANYTHING-X
- **Python distribution:** `reverse-anything-x`
- **Package version source:** `src/reverse_anything_x/__init__.py`
- **CLI:** `reverse-anything` / `reverse-anything-x`

## Pre-release checklist

1. Confirm the intended version in `src/reverse_anything_x/__init__.py`.
2. Update `CHANGELOG.md` and `ROADMAP.md` with implemented changes only.
3. Run `python -m unittest discover -s tests -v`.
4. Run `python -m compileall -q src`.
5. Build and inspect the wheel and source distribution in a clean environment.
6. Confirm the installed distribution version matches `reverse-anything --version`.
7. Review `git status` and staged changes.
8. Exclude WORKSPACE contents, target binaries, decompiler output, databases, secrets and personal data.
9. Verify all SVG assets and repository links.
10. Confirm the GitHub Actions matrix is green on the exact release commit.

## Create a GitHub release

After all checks pass, create a tag matching the package version (for example `v4.3.0`) and publish release notes from the matching changelog section. Do not publish a release merely because a version string exists; the tag, built artifacts, tests and changelog must all refer to the same commit.

## Installation verification

```powershell
python -m pip install .
reverse-anything --version
reverse-anything doctor
```

Install Ghidra, radare2, JADX, Apktool, ILSpy and optional REA separately according to [ENGINE_SETUP.md](ENGINE_SETUP.md). These external engines are not bundled in the Python package.
