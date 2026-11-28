# REVERSE ANYTHING X — Repository Setup and Release Guide

## Canonical metadata

- **Project name:** REVERSE ANYTHING X
- **Recommended repository name:** `reverse-anything-x`
- **Description:** `Local-first multi-engine toolkit for authorised static analysis, decompilation workflows, provenance-labelled evidence indexing, and evidence-driven reconstruction.`
- **Topics:** use the list in [KEYWORDS_AND_DISCOVERY.md](KEYWORDS_AND_DISCOVERY.md).

## GitHub repository rename

The current repository URL remains `mustafaalhaj/omniverse-infinity-x` because the connected GitHub integration does not expose repository-settings rename. An owner/admin can rename it through **Settings → General → Repository name** to `reverse-anything-x`. Then update local Git remotes:

```powershell
git remote set-url origin https://github.com/mustafaalhaj/reverse-anything-x.git
```

## Release checklist

1. Run `python -m unittest discover -s tests -v`.
2. Run `python -m compileall -q src`.
3. Check `git status` and staged changes.
4. Exclude WORKSPACE contents, target binaries, decompiler outputs, secrets, databases and personal data.
5. Confirm package version, CLI version, changelog and README agree.
6. Verify all README and documentation SVGs render.
7. Publish a GitHub Release only after CI passes on the target commit.
