# Publishing REVERSE ANYTHING X

## Canonical repository identity

- **Project:** REVERSE ANYTHING X
- **GitHub repository:** [mustafaalhaj/REVERSE-ANYTHING-X](https://github.com/mustafaalhaj/REVERSE-ANYTHING-X)
- **Python distribution:** `reverse-anything-x`
- **Python package:** `reverse_anything_x`
- **CLI commands:** `reverse-anything` and `reverse-anything-x`
- **Description:** `Local-first multi-engine toolkit for authorised static analysis, decompilation workflows, provenance-labelled evidence indexing, and evidence-driven reconstruction.`

## Clone and update

```powershell
git clone https://github.com/mustafaalhaj/REVERSE-ANYTHING-X.git
cd REVERSE-ANYTHING-X
git remote -v
```

If you already have a clone from the old repository URL, update its remote:

```powershell
git remote set-url origin https://github.com/mustafaalhaj/REVERSE-ANYTHING-X.git
git remote -v
```

## GitHub About metadata

Set the repository description to the exact description above. Apply the topics listed in [KEYWORDS_AND_DISCOVERY.md](KEYWORDS_AND_DISCOVERY.md). Add the README as the repository homepage only if you have a separate project website; otherwise leave Homepage empty.

## Publish from Windows PowerShell

```powershell
git status
python -m unittest discover -s tests -v
python -m compileall -q src
git add .
git diff --cached --stat
git commit -m "Describe the REVERSE ANYTHING X change"
git push origin main
```

Before publishing, ensure no WORKSPACE contents, APK/AAB/IPA/EXE/DLL samples, databases, decompiler outputs, secrets or personal data are staged. Verify all README and documentation SVGs render.
