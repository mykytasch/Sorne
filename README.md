# Sorne

**Native macOS workspace for [Claude Managed Agents](https://platform.claude.com/docs/en/managed-agents/quickstart) on game repositories — validated Pull Requests, LFS-safe sparse checkout, and the API cost shown on every reply. Bring your own Anthropic key. MIT.**

![Sorne: projects and chats on the left, a continuous chat with per-reply cost in the center, colored diff and PR inspector on the right](docs/screenshot.png)
*Screenshot uses fictional demo data (`scripts/seed_demo.py`).*

> **About the credits.** Anthropic's [help article on monthly API credits](https://support.claude.com/en/articles/17154008-monthly-api-credits-for-max-ultra-and-team-plans) lists **$100/month for Max and $200/month for Ultra** (Team plans: per seat), claimed by linking a Claude Console organization. Unused credits **expire at the end of each billing cycle**. They apply to the Claude API, the Agent SDK and **Claude Managed Agents** — which is what Sorne runs on — but **not** to interactive Claude Code. *(Checked against that page on 2026-12-20; plans and rules change, so verify before relying on them.)*

## Why I built this

I had bonus Anthropic API credits, a MacBook on the road, a couple of large Unity/Unreal repositories and a remote QA team waiting for narrative rewrites. I wanted to spend those credits directly through the official API — not through another subscription — with a real native UI, without downloading gigabytes of game assets, and with a validator standing between the agent and the QA team's build.

## What it does

- **Three-column workspace:** projects + chat history · a continuous chat · an inspector (changed files with a colored diff, environment, pull requests).
- **Cost on every reply:** each agent reply is followed by *“This reply: $0.14 · Chat total: $0.31”*. The figure is the **list-price cost reported by the API's usage events**; what actually gets deducted from credits or invoices may differ.
- **One cloud session per chat.** Follow-ups continue the same session, branch and PR. Pure questions (“which nodes lead to the tavern?”) are answered without opening a PR.
- **Validator gate before every PR.** The agent must run `validate_narrative.py` (JSON/CSV validity, duplicate IDs, empty lines, broken node links, missing localization strings). “Dirty main” rule: pre-existing errors in the task's files are fixed on the agent's branch and listed in the PR as `Fixed pre-existing issue:`.
- **Large-repo hygiene.** The agent is instructed to use `GIT_LFS_SKIP_SMUDGE=1` and `git sparse-checkout`, and never to touch binary assets (`*.uasset`, `*.fbx`, `Library/`, …). This is an instruction to the agent, not a hard technical barrier.
- **Projects:** create a new private GitHub repo, connect an existing one with a native folder picker, archive or delete projects and chats (deleting only removes them from the app — never from GitHub or your disk).
- **Modes:** *Turbo* (auto-actions) and *Audit only*; model selector (Sonnet / Opus).
- **Native shell:** a small WKWebView app (no Electron), a launchd background service, Keychain for secrets, optional phone access through Tailscale Serve with a PIN.

## Architecture

```
Sorne.app (WKWebView)  ──►  panel.py (127.0.0.1:8765, launchd, SQLite)
                               │  Anthropic Managed Agents API (sessions, event stream)
                               │  gh CLI (repos, PRs, compare diffs)
                               ▼
              cloud sandbox: clones repo, edits, validates, pushes, opens PR (GitHub MCP)
```

## Install

Requirements: macOS 12+, Xcode command-line tools (`swiftc`), Homebrew, an Anthropic API key, a GitHub account.

```bash
git clone https://github.com/mykytasch/Sorne && cd Sorne
./install.sh --dock --login-item                       # flags are optional
security add-generic-password -U -a "$USER" -s sorne-anthropic-key -w   # paste your key (input hidden)
gh auth login
sorne-init                                             # creates the cloud environment, vault and agents (once)
open -a Sorne
```

CLI: `sorne --repo owner/repo --task "..."`. `sorne-set-github-token` stores a fine-grained PAT in the Keychain **and** the cloud vault. `sorne-setup-tailscale` sets up PIN-protected phone access.

## Security notes — please read

- **Turbo mode gives the agent write access** to the repositories you connect (branches, commits, PRs) without confirmation prompts. `merge_pull_request`, file deletion and forking are disabled in the agent config; every other GitHub-MCP tool asks for confirmation and is therefore *not* executed automatically.
- **Audit mode is an instruction to the agent, not a technical lock.** Use a read-only token if you need a hard guarantee.
- Use a **fine-grained PAT** limited to your game repos (Contents + Pull requests: read/write). Until you set one, the app falls back to the broad `gh` token and the badge reads “Wide”.
- Secrets live in the macOS Keychain (`sorne-anthropic-key`, `sorne-github-pat`, `sorne-remote-pin`). Never commit keys; `.gitignore` excludes local state files.
- The panel listens on `127.0.0.1` only. Remote access goes through `tailscale serve`, needs a PIN (rate-limited, HttpOnly cookie), and the login page is visible to anyone in your tailnet — keep it private.
- Sessions have a budget cap (`max_list_cost`): $10 per chat, $5 per `sorne` CLI run.

## Status and limitations

- Personal project, **unofficial** — not affiliated with or endorsed by Anthropic. It targets a beta API: model IDs, tool names and parameters (`sorne-agent*.md`) follow the docs at the time of writing and may change.
- Run end-to-end on one Mac. **The one-command installer has not been tested on a clean machine.**
- macOS only. The validator expects the simple JSON/CSV layout in `validate_narrative.py` — adapt it to your data format.
- No screen/Computer-Use automation is included, on purpose.

## License

MIT — see [LICENSE](LICENSE).
