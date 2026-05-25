# SETUP — Read this first

Hi Abhay,

This is the working `agentforce-compliance` open-source library, v0.1.

You don't need to make any decisions. Everything is configured. There's one batch file you double-click. That's the whole flow.

## What's in this folder

| File / Folder | Purpose |
|---|---|
| `push-to-github.bat` | **Double-click this.** Pushes to your GitHub. |
| `README.md` | The public-facing README that will show up on GitHub |
| `LICENSE` | MIT license |
| `CONTRIBUTING.md` | How others can add rule packs to the project |
| `pyproject.toml` | Python package metadata |
| `src/` | The library source code |
| `tests/` | The test suite (10 tests, all passing) |
| `examples/` | Working example: SEBI finfluencer detection |

## What to do — in order

### Step 1: Confirm prerequisites are installed on your Windows machine

Open Command Prompt (or PowerShell) and run these three commands. If any fail, install the missing tool from the linked page:

```
git --version
```
If this fails, install Git from https://git-scm.com/download/win

```
gh --version
```
If this fails, install GitHub CLI from https://cli.github.com/

```
gh auth status
```
If this says you're not logged in, run `gh auth login` and authenticate with your `abhayla` GitHub account.

### Step 2: Double-click `push-to-github.bat`

That's it. The script:
- Checks prerequisites
- Initializes git
- Creates the repo at `github.com/abhayla/agentforce-compliance`
- Pushes everything
- Tells you the URL when done

### Step 3: Reply in our next chat with the GitHub URL

So I can prepare the Hacker News and LinkedIn launch posts that link to the live repo.

## Why this approach

The library has to be pushed from your machine because GitHub authentication is tied to your identity. I cannot push from my sandbox because I have no GitHub account that you would want to own this repository.

The batch file packages every decision and every step so the only thing you do is double-click. No editing, no choices, no judgment calls.

## What I picked for you (so you don't have to)

- **GitHub location:** `github.com/abhayla/agentforce-compliance`
- **Package contact email:** `contact@agentforce-compliance.dev` (placeholder — does not need to be a real email until you buy the domain, which costs ~$12/year and can wait until the project has traction)
- **License:** MIT
- **Repo visibility:** Public
- **Default branch:** main
- **Commit message:** "Initial v0.1 release: SEBI rule pack + Claude reviewer + tests"

## What happens if something goes wrong

The script prints any error message and pauses so you can read it. The two most likely issues:

- **"git push failed"** — usually means a network blip. Run the batch file again.
- **"Repo creation failed"** — usually means a repo with that name already exists on your account. Either rename your existing one or delete it on github.com, then re-run.

Anything else, paste the error into our next chat and I'll fix it.

---

If you want to verify the package works locally before pushing, you can run from this folder:

```
pip install -e .[dev]
pytest tests/ -v
```

You should see 10 tests pass.

— Claude
