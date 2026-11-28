# Publishing REVERSE ANYTHING X to GitHub

## Suggested repository metadata

- **Repository name:** `reverse-anything-x`
- **Description:** `Local-first software reverse-engineering toolkit for authorized analysis, static inspection, decompilation, source-recovery assessment, and evidence-driven reconstruction.`
- **Topics:** `reverse-engineering`, `reverse-engineering-tools`, `software-analysis`, `static-analysis`, `decompilation`, `source-recovery`, `software-reconstruction`, `android-apk`, `apk-analysis`, `binary-analysis`, `dotnet`, `ios-analysis`, `sqlite`, `web-analysis`, `ai-agent`, `agent-skills`, `python`, `local-first`
- **Visibility:** choose Public only after reviewing all contents and confirming you have rights to publish them.

## Rename an existing repository

If this project is already hosted as `omniverse-infinity-x`, open the repository on GitHub and go to **Settings → General → Repository name**. Change it to `reverse-anything-x` and save. GitHub normally redirects the old repository URL, but update local Git remotes so future pushes use the new URL:

```powershell
git remote set-url origin https://github.com/mustafaalhaj/reverse-anything-x.git
git remote -v
```

The Python import package remains `omniverse` for backward compatibility; the installed CLI command is now `reverse-anything`.

## Update the GitHub description and topics

On the repository page, choose **Edit repository details** (or Settings → General) and set the description shown above. Add the suggested topics in the repository's About section. GitHub topics are separate from keywords in `pyproject.toml` and the README; both help describe the project, but only GitHub topics appear as repository tags.

## Push from Windows PowerShell

Open PowerShell in the local `reverse-anything-x` folder:

```powershell
git status
git add .
git diff --cached --stat
git commit -m "Rebrand as REVERSE ANYTHING X"
git push
```

If the local remote is not configured:

```powershell
git remote add origin https://github.com/mustafaalhaj/reverse-anything-x.git
git push -u origin main
```

## Before publishing

- Confirm `git status` does not list target binaries or private files.
- Never commit `WORKSPACE`, APK/IPA/EXE files, generated decompiler outputs, customer databases or secrets.
- Review the LICENSE and ensure you have rights to publish every file.
- Run `python -m unittest discover -s tests -v` before pushing.
- After pushing, confirm the README renders and the images under `docs/assets/` load.
- Add a release tag only after testing the published version.
