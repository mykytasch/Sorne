#!/usr/bin/env python3
"""sorne: one-shot CLI. Starts a cloud agent session, streams the answer, prints session, validation, PR and cost."""
import argparse, json, os, pathlib, re, secrets, subprocess, sys
import anthropic

here = pathlib.Path(__file__).resolve().parent
def keychain(name):
    r = subprocess.run(["security", "find-generic-password", "-s", name, "-w"], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None

ap = argparse.ArgumentParser(prog="sorne")
ap.add_argument("--repo", required=True); ap.add_argument("--base", default="main")
ap.add_argument("--task", required=True)
ap.add_argument("--slug", default="task")
ap.add_argument("--paths", default="Narrative", help="comma-separated folders for sparse-checkout")
ap.add_argument("--branch", help="continue on an existing branch (follow-up)")
a = ap.parse_args()

os.environ["ANTHROPIC_API_KEY"] = keychain("sorne-anthropic-key") or sys.exit("No key in Keychain (service: sorne-anthropic-key)")
pat = keychain("sorne-github-pat")
if not pat:
    print("WARNING: no fine-grained PAT in Keychain (sorne-github-pat); falling back to the broad `gh` token", file=sys.stderr)
    pat = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True).stdout.strip()
client = anthropic.Anthropic()
agent_id = json.loads((here / "claude-lock.json").read_text())["resources"]["./sorne-agent.md"]["id"]
vault_id = (here / ".vault_id").read_text().strip()
env_id = (here / ".environment_id").read_text().strip()

branch = a.branch or f"sorne/{re.sub(r'[^a-z0-9-]+','-',a.slug.lower()).strip('-')}-{secrets.token_hex(3)}"
validator = (here / "validate_narrative.py").read_text()
where = (f"This is a FOLLOW-UP: branch {branch} already exists and has an open PR. Check it out (git fetch; git checkout), add a NEW commit, push to the same branch and update the PR description. Do not create new branches or PRs."
         if a.branch else f"Working branch (create it from a fresh origin/{a.base}; it is new and unique): {branch}. PR into {a.base}.")
prompt = f"""{a.task}

{where}
Push only to that branch.

Dirty-main rule: if the validator fails because of errors that existed BEFORE your edits (in files related to the task, including broken transitions), do not stop: fix them minimally yourself on your branch and list them in the PR description as `Fixed pre-existing issue: <what and where>`. Open the PR only after VALIDATION OK.
Environment: run `export GIT_LFS_SKIP_SMUDGE=1` first; for large repos `git sparse-checkout set {' '.join(a.paths.split(','))}`. Do not touch binary assets.
Validator: save it to /tmp/validate_narrative.py and run `python3 /tmp/validate_narrative.py <narrative dir>` BEFORE pushing:
```python
{validator}
```
At the end print lines: `VALIDATION: OK|FAIL`, `PR: <url>`."""

session = client.beta.sessions.create(
    agent=agent_id, environment_id=env_id, vault_ids=[vault_id], title=a.task[:100],
    budget={"type": "limit", "max_list_cost": {"amount": "500", "currency": "USD"}},
    resources=[{"type": "github_repository", "url": f"https://github.com/{a.repo}",
                "authorization_token": pat, "checkout": {"type": "branch", "name": a.branch or a.base}}],
    initial_events=[{"type": "user.message", "content": [{"type": "text", "text": prompt}]}],
)
print("session:", session.id, "| branch:", branch, flush=True)
text, cost, parked = [], "0", None
for ev in client.beta.sessions.events.stream(session.id):
    if ev.type == "agent.message":
        t = "".join(getattr(b, "text", "") for b in ev.content); text.append(t); print(t, flush=True)
    elif ev.type == "session.usage":
        cost = ev.usage.list_cost.amount; print(f"COST: ${int(cost)/100:.2f}", flush=True)
    elif ev.type == "session.status_idle":
        sr = getattr(ev, "stop_reason", None)
        if sr is not None and sr.type == "requires_action": parked = "the agent is waiting for confirmation of an action blocked by policy"
        break
    elif ev.type == "session.status_terminated": break
full = "\n".join(text)
pr = re.findall(r"https://github\.com/[^\s)>\]]+/pull/\d+", full)
val = re.findall(r"VALIDATION:\s*(OK|FAIL)", full)
print("\n===== SUMMARY =====")
print("session   :", session.id); print("validation:", val[-1] if val else "no data")
print("PR        :", pr[-1] if pr else "not opened"); print(f"cost      : ${int(cost)/100:.2f}")
if parked: print("NOTE      :", parked)
