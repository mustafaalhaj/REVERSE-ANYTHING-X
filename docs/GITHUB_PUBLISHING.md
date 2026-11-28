# Publishing This Project to GitHub

## Suggested repository metadata

- **Repository name:** `omniverse-infinity-x`
- **Description:** `Local-first reverse-engineering skills and tools for authorized software analysis, source-recovery assessment, and evidence-driven reconstruction.`
- **Topics:** `reverse-engineering`, `software-analysis`, `agent-skills`, `android-apk`, `decompilation`, `sqlite`, `python`, `reconstruction`, `static-analysis`
- **Visibility:** choose Public only after reviewing all contents and confirming you have rights to publish them.

## GitHub website method

1. Sign in to GitHub.
2. Open the **New repository** page: https://github.com/new
3. Set the repository name to `omniverse-infinity-x`.
4. Add the description above.
5. Choose Public or Private. Start Private if unsure.
6. Do not initialise with a README, license, or .gitignore; this local repository already contains them.
7. Create the repository.
8. Follow the push commands below.

## Push from Windows PowerShell

Open PowerShell in the local `omniverse-infinity-x` folder:

```powershell
git init -b main
git add .
git status
git diff --cached --stat
git commit -m "Initial public release: OMNIVERSE INFINITY X 4.0.0"
git remote add origin https://github.com/YOUR-USERNAME/omniverse-infinity-x.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub login. Git will request browser authentication if required. Do not paste passwords or access tokens into source files or commit messages.

## GitHub CLI alternative

If `gh` is installed and authenticated with `gh auth login`:

```powershell
git init -b main
git add .
git status
git commit -m "Initial public release: OMNIVERSE INFINITY X 4.0.0"
gh repo create omniverse-infinity-x --source=. --remote=origin --push --public
```

Use `--private` instead of `--public` if you want to review the repository privately first.

## Before publishing

- Confirm `git status` does not list target binaries or private files.
- Never commit `WORKSPACE`, APK/IPA/EXE files, generated decompiler outputs, customer databases or secrets.
- Review the LICENSE and ensure you have rights to publish every file.
- Run `python -m unittest discover -s tests -v` before pushing.
- After pushing, confirm the README renders and the images under `docs/assets/` load.
- Add a release tag only after testing the published version.
