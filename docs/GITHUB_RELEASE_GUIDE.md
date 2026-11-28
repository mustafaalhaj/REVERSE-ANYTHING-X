# GitHub Repository Setup and Release Guide

## Recommended repository metadata

- **Repository name:** `omniverse-infinity-x`
- **Description:** `Local-first AI-agent skills and tools for authorized reverse engineering, source recovery assessment, and software reconstruction.`
- **Topics:** `reverse-engineering`, `agent-skills`, `android-apk`, `decompilation`, `software-analysis`, `sqlite`, `python`, `static-analysis`, `reconstruction`.
- **Suggested initial visibility:** Private until all files and licensing have been reviewed; make Public when ready.

## Create the repository

1. Sign in to GitHub and open https://github.com/new.
2. Enter `omniverse-infinity-x` as the repository name.
3. Add the description above.
4. Select Public or Private.
5. Do not initialise with README, license or `.gitignore`; this local project already includes them.
6. Create the repository.

## Publish from Windows PowerShell

Open PowerShell in the local repository folder and run:

```powershell
git init -b main
git add .
git status
git diff --cached --stat
git commit -m "Initial release: OMNIVERSE INFINITY X 4.0.0"
git remote add origin https://github.com/YOUR-USERNAME/omniverse-infinity-x.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub login. Complete GitHub's browser authentication when prompted. Never paste passwords or tokens into source files or commands.

## Publish with GitHub CLI

If GitHub CLI is installed and authenticated (`gh auth login`):

```powershell
git init -b main
git add .
git status
git commit -m "Initial release: OMNIVERSE INFINITY X 4.0.0"
gh repo create omniverse-infinity-x --source=. --remote=origin --push --public
```

Use `--private` if you want a private repository first.

## Before pushing

- Run the test suite.
- Review `git status` and staged changes.
- Do not include `WORKSPACE`, APK/AAB/IPA/EXE/DLL files, databases, decompiler outputs, secrets, or personal data.
- Confirm you have rights to publish all documentation and source files.
- After pushing, open the repository page and confirm the README SVG images render.
- Add a GitHub Release only after the published repository passes CI.
