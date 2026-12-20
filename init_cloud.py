#!/usr/bin/env python3
"""One-time setup of cloud resources: environment, vault + GitHub MCP credential, and the two agents (via `ant apply`)."""
import pathlib, subprocess, sys
import anthropic
here = pathlib.Path(__file__).resolve().parent
sec = lambda *a: subprocess.run(["security", *a], capture_output=True, text=True).stdout.strip()
key = sec("find-generic-password", "-s", "sorne-anthropic-key", "-w")
if not key: sys.exit("Store your Anthropic key first:\n  security add-generic-password -U -a \"$USER\" -s sorne-anthropic-key -w")
pat = sec("find-generic-password", "-s", "sorne-github-pat", "-w") or subprocess.run(["gh", "auth", "token"], capture_output=True, text=True).stdout.strip()
if not pat: sys.exit("No GitHub token: run `gh auth login` or sorne-set-github-token first.")
c = anthropic.Anthropic(api_key=key)
if not (here / ".environment_id").exists():
    e = c.beta.environments.create(name="sorne-env", config={"type": "cloud", "networking": {"type": "unrestricted"}})
    (here / ".environment_id").write_text(e.id); print("environment:", e.id)
if not (here / ".vault_id").exists():
    v = c.beta.vaults.create(display_name="sorne-github")
    c.beta.vaults.credentials.create(vault_id=v.id, display_name="github", auth={"type": "static_bearer", "mcp_server_url": "https://api.githubcopilot.com/mcp/", "token": pat})
    (here / ".vault_id").write_text(v.id); print("vault:", v.id)
import os
env = {**os.environ, "ANTHROPIC_API_KEY": key}
for f in ("sorne-agent.md", "sorne-agent-opus.md"):
    subprocess.run(["ant", "apply", f, "--yes"], cwd=here, env=env, check=True)
print("Done. Agent IDs are in claude-lock.json.")
