# Publishing REVERSE ANYTHING X

## Canonical project identity

- **Project name:** REVERSE ANYTHING X
- **Recommended repository name:** `reverse-anything-x`
- **Description:** `Local-first multi-engine toolkit for authorised static analysis, decompilation workflows, provenance-labelled evidence indexing, and evidence-driven reconstruction.`
- **Topics:** see [KEYWORDS_AND_DISCOVERY.md](KEYWORDS_AND_DISCOVERY.md).

## Repository URL and metadata

The current GitHub repository is still hosted at `mustafaalhaj/omniverse-infinity-x`. The source identity is being standardised on REVERSE ANYTHING X, but the connected GitHub interface does not expose the repository-settings rename operation. To make the GitHub URL match the project name, an owner/admin must open **Settings → General → Repository name**, set it to `reverse-anything-x`, and save.

After the rename, update the local remote:

```powershell
git remote set-url origin https://github.com/mustafaalhaj/reverse-anything-x.git
git remote -v
```

Set the repository description and topics from the values above. Review public visibility and licence before release.

## Publish from Windows PowerShell

```powershell
git status
git add .
git diff --cached --stat
git commit -m "Release REVERSE ANYTHING X"
git push
```

Before publishing, ensure no WORKSPACE files, APK/AAB/IPA/EXE/DLL samples, databases, decompiler outputs, secrets or personal data are staged. Run the test suite and verify that SVG images render.
