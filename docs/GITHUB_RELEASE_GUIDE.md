# REVERSE ANYTHING X — Repository Setup and Release Guide

## Recommended repository metadata

- **Repository name:** `reverse-anything-x`
- **Description:** `Local-first software reverse-engineering toolkit for authorized analysis, static inspection, decompilation, source-recovery assessment, and software reconstruction.`
- **Topics:** `reverse-engineering`, `reverse-engineering-tools`, `software-analysis`, `static-analysis`, `decompilation`, `source-recovery`, `software-reconstruction`, `android-apk`, `apk-analysis`, `binary-analysis`, `dotnet`, `ios-analysis`, `sqlite`, `web-analysis`, `ai-agent`, `agent-skills`, `python`, `local-first`.
- **Suggested initial visibility:** Private until all files and licensing have been reviewed; make Public when ready.

## Rename the existing repository

On GitHub, open **Settings → General → Repository name**, change `omniverse-infinity-x` to `reverse-anything-x`, and save. Then update the local remote:

```powershell
git remote set-url origin https://github.com/mustafaalhaj/reverse-anything-x.git
```

The legacy Python import package `omniverse` and CLI alias `omniverse` are retained for compatibility. The preferred installed command is `reverse-anything`.

## Update About details

Set the repository description to the text above. Add the suggested GitHub topics to the About section; the README and Python package metadata already list searchable project keywords.

## Publish from Windows PowerShell

Open PowerShell in the local repository folder:

```powershell
git status
git add .
git status
git diff --cached --stat
git commit -m "Rebrand as REVERSE ANYTHING X"
git push
```

If you are configuring a new remote:

```powershell
git remote add origin https://github.com/mustafaalhaj/reverse-anything-x.git
git push -u origin main
```

## Before pushing

- Run the test suite.
- Review `git status` and staged changes.
- Do not include `WORKSPACE`, APK/AAB/IPA/EXE/DLL files, databases, decompiler outputs, secrets, or personal data.
- Confirm you have rights to publish all documentation and source files.
- After pushing, open the repository page and confirm the README SVG images render.
- Add a GitHub Release only after the published repository passes CI.
