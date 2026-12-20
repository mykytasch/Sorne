#!/usr/bin/env python3
"""One prompt: updates the fine-grained GitHub PAT in BOTH the macOS Keychain and the cloud Vault."""
import getpass, hashlib, json, os, pathlib, subprocess, sys, urllib.request
import anthropic
here = pathlib.Path(__file__).resolve().parent
sec = lambda *a: subprocess.run(["security", *a], capture_output=True, text=True)
key = sec("find-generic-password", "-s", "sorne-anthropic-key", "-w").stdout.strip()
if not key: sys.exit("No Anthropic key in Keychain (service: sorne-anthropic-key).")
tok = os.environ.get("SORNE_NEW_PAT") or getpass.getpass("New fine-grained PAT (input hidden): ").strip()
if not tok.startswith("github_pat_"): sys.exit("Not a fine-grained token (must start with github_pat_). Nothing changed.")
try:
    r = urllib.request.urlopen(urllib.request.Request("https://api.github.com/user", headers={"Authorization": f"Bearer {tok}", "User-Agent": "narrative"}), timeout=15)
    print("GitHub accepted the token for:", json.load(r)["login"])
except Exception as e: sys.exit(f"GitHub rejected the token: {e}. Nothing changed.")
vault = (here / ".vault_id").read_text().strip()
client = anthropic.Anthropic(api_key=key)
cred = next((c for c in client.beta.vaults.credentials.list(vault_id=vault) if getattr(c, "archived_at", None) is None), None)
if not cred: sys.exit("No active credential in the Vault.")
client.beta.vaults.credentials.update(cred.id, vault_id=vault, auth={"type": "static_bearer", "token": tok})
print("Vault updated:", vault, cred.id)
r = sec("add-generic-password", "-U", "-a", os.environ.get("USER", "user"), "-s", "sorne-github-pat", "-w", tok)
if r.returncode: sys.exit("Keychain write failed: " + r.stderr)
(here / ".vault_sync").write_text(hashlib.sha256(tok.encode()).hexdigest()); os.chmod(here / ".vault_sync", 0o600)
print("Keychain updated. The panel badge becomes “GitHub Token: Fine-grained” within a minute.")
