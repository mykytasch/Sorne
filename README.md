# Sorne

**Native workspace for [Claude Managed Agents](https://platform.claude.com/docs/en/managed-agents/quickstart) on game repositories — validated Pull Requests, LFS-safe sparse checkout, and the API cost shown on every reply. Bring your own Anthropic key. macOS (stable) · Windows (experimental). MIT.**

![Sorne: projects and chats on the left, a continuous chat with per-reply cost in the center, colored diff and PR inspector on the right](docs/screenshot.png)
*Screenshot uses fictional demo data (`scripts/seed_demo.py`).*

## Why I built this

I had bonus Anthropic API credits, a MacBook on the road, large Unity/Unreal repositories and a remote QA team waiting for narrative rewrites. Two facts from the vendors' own documentation (checked on 2026-12-20 — prices and rules change, please re-check):

1. **Claude plans include monthly API credits that expire.** Anthropic's [help article](https://support.claude.com/en/articles/17154008-monthly-api-credits-for-max-ultra-and-team-plans) lists **$100/month for Max and $200/month for Ultra** (Team plans: per seat). Unused credits **expire at the end of each billing cycle**. They cover the Claude API, the Agent SDK and **Claude Managed Agents** — what Sorne runs on — but **not interactive Claude Code**.
2. **Grok Build (the former Cursor editor) gates its own-API-key support behind paid tiers.** Per SpaceXSI's docs, the **Plus ($8/mo)** plan has “no … third-party models, or your own API keys” and the plans table shows third-party models as *Not available* on **Free** and **Plus**; they start with **Premium ($30/mo)** — see [Models & pricing](https://docs.grok.com/build/agents-window/models-and-pricing), [pricing](https://docs.grok.com/x-subscription/pricing) and [Bring your own API key](https://grok.com/help/models-and-usage/api-keys).

So if your goal is simply to **spend your own Anthropic credits directly on the official API**, without adding another subscription, Sorne is a free, open-source way to do that for game-data and narrative repositories, with the exact list-price cost visible after every reply. It is a focused tool — not a general-purpose code editor.

## What it does

- **Three-column workspace** (app window or browser): projects + chat history · a continuous chat · an inspector (changed files with a colored diff, environment, pull requests).
- **Cost on every reply:** each agent reply is followed by *“This reply: $0.14 · Chat total: $0.31”*. The figure is the **list-price cost reported by the API's usage events**; what actually gets deducted from credits or invoices may differ.
- **One cloud session per chat.** Follow-ups continue the same session, branch and PR. Pure questions (“which nodes lead to the tavern?”) are answered without opening a PR.
- **Validator gate before every PR.** The agent must run `validate_narrative.py` (JSON/CSV validity, duplicate IDs, empty lines, broken node links, missing localization strings). “Dirty main” rule: pre-existing errors in the task's files are fixed on the agent's branch and listed in the PR as `Fixed pre-existing issue:`.
- **Large-repo hygiene.** The agent is instructed to use `GIT_LFS_SKIP_SMUDGE=1` and `git sparse-checkout`, and never to touch binary assets (`*.uasset`, `*.fbx`, `Library/`, …). This is an instruction to the agent, not a hard technical barrier.
- **Keys are entered in the app window** (first-run setup / ⚙ Settings): your Anthropic key, an optional GitHub token and an optional remote PIN go into the system secret store; Sorne then creates the cloud environment, vault and agents for you. No terminal needed.
- **Projects:** create a new private GitHub repo, connect an existing one with a native folder picker, archive or delete projects and chats (deleting only removes them from the app — never from GitHub or your disk).
- **Modes:** *Turbo* (auto-actions) and *Audit only*; model selector (Sonnet / Opus).
- **Lightweight shell:** a small native window around a local web UI (WKWebView on macOS, Edge/Chrome app-mode on Windows — no Electron), a background service, secrets in the OS store, optional phone access through Tailscale Serve with a PIN.

## Install

You need an [Anthropic API key](https://platform.claude.com/settings/keys) and a GitHub token (a fine-grained PAT with *Contents* and *Pull requests* read/write on your game repos is recommended).

**macOS** (12+, Xcode command-line tools, Homebrew):

```bash
git clone https://github.com/mykytasch/Sorne && cd Sorne
./install.sh --dock --login-item        # flags are optional
open -a Sorne                           # the setup window asks for your keys
```

**Windows 10/11** (PowerShell) — *experimental*:

```powershell
git clone https://github.com/mykytasch/Sorne; cd Sorne
.\install.ps1 -Startup                  # -Startup is optional (start the panel at login)
# then launch "Sorne" from the Desktop / Start Menu; the setup window asks for your keys
```

CLI (optional): `sorne --repo owner/repo --task "..."`, `sorne-init`, `sorne-set-github-token`. Phone access (macOS): `sorne-setup-tailscale`; on Windows run `tailscale serve --bg 8765` yourself and set the PIN in ⚙ Settings.

## Architecture

```
Sorne window (WKWebView / Edge app mode) ──►  panel.py (127.0.0.1:8765, SQLite, background service)
                                                │  Anthropic Managed Agents API (sessions, event stream)
                                                │  gh CLI (repos, PRs, compare diffs)
                                                ▼
                         cloud sandbox: clones repo, edits, validates, pushes, opens PR (GitHub MCP)
```

## Security notes — please read

- **Turbo mode gives the agent write access** to the repositories you connect (branches, commits, PRs) without confirmation prompts. `merge_pull_request`, file deletion and forking are disabled in the agent config (`agents/*.json`); every other GitHub-MCP tool asks for confirmation and is therefore *not* executed automatically.
- **Audit mode is an instruction to the agent, not a technical lock.** Use a read-only token if you need a hard guarantee.
- Prefer a **fine-grained PAT** limited to your game repos. If you only have a broad token (e.g. from `gh auth login`), Sorne works but the badge reads “Wide”.
- Secrets live in the OS secret store (macOS Keychain; Windows Credential Manager / Linux Secret Service via `keyring`): `sorne-anthropic-key`, `sorne-github-pat`, `sorne-remote-pin`. Never commit keys; `.gitignore` excludes local state files. The GitHub token is also stored in your Anthropic **vault** so the cloud agent can reach GitHub.
- The panel listens on `127.0.0.1` only. Setup/folder-picker endpoints refuse remote requests. Remote access goes through `tailscale serve`, needs a PIN (rate-limited, HttpOnly cookie), and the login page is visible to anyone in your tailnet — keep it private.
- Sessions have a budget cap (`max_list_cost`): $10 per chat, $5 per `sorne` CLI run.

## Status and limitations

- Personal project, **unofficial** — not affiliated with or endorsed by Anthropic. It targets a beta API: model IDs, tool names and parameters (`agents/*.json`) follow the docs at the time of writing and may change.
- **Tested:** macOS on Apple Silicon — the installer into an isolated app/bin directory, the in-window setup against the real API (key validation, cloud resource creation, in-place update, a chat on the created agents), chats, follow-ups, archive/delete. **Not yet tested:** a completely fresh Mac or user account, and **Windows/Linux (all Windows scripts are unverified)** — bug reports welcome.
- The validator expects the simple JSON/CSV layout in `validate_narrative.py` — adapt it to your data format.
- No screen/Computer-Use automation is included, on purpose.

## License

MIT — see [LICENSE](LICENSE).
