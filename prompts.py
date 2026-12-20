"""Prompt builders shared by the panel and the CLI."""
import pathlib, paths
HERE = paths.RES
MARK_OK, MARK_FAIL = "CHECK_RESULT_OK", "CHECK_RESULT_FAIL"
def check_section(check_cmd):
    c = (check_cmd or "").strip()
    if not c:
        return "No automated check is configured for this project: before pushing, review `git status` and `git diff` for unintended changes."
    if "validate_narrative.py" in c:
        v = (HERE / "validate_narrative.py").read_text(); c2 = c.replace("validate_narrative.py", "/tmp/validate_narrative.py")
        return (f"Save this validator to /tmp/validate_narrative.py:\n```python\n{v}\n```\nthen, from the repository root, run `({c2}) && echo {MARK_OK} || echo {MARK_FAIL}` BEFORE every push.")
    return f"From the repository root, run `({c}) && echo {MARK_OK} || echo {MARK_FAIL}` BEFORE every push."
def first_prompt(repo, base, branch, paths, check_cmd, text, followup=False):
    sparse = f"; the repository may be large, so use `git sparse-checkout set {' '.join(p.strip() for p in paths.split(',') if p.strip())}` to fetch only what you need" if (paths or "").strip() else ""
    where = (f"This is a FOLLOW-UP: branch {branch} already exists and has an open PR. Check it out (git fetch; git checkout), add a NEW commit, push to the same branch and update the PR description. Do not create new branches or PRs."
             if followup else
             f"Working branch of THIS chat: {branch} (create it from a fresh origin/{base} on the first edit; in later messages keep committing to the same branch and update the same PR; never create new branches or PRs). Push only to it; the PR targets {base}.")
    return f"""You are a general-purpose AI assistant and engineer in a continuous chat with the user, with the GitHub repository {repo} cloned in your sandbox. You are not restricted to any single role or domain — help with whatever the user asks (strategy, analysis, writing, brainstorming, code, data). Reply in the language the user writes in.
If the request is a question or analysis (e.g. "which modules use this function?"), answer from the files: no edits, no branches, no PR. If a change is needed, work in phases: (1) understand the affected code/data, (2) make a minimal, focused change that follows the existing conventions and keeps public interfaces, schemas and IDs stable, (3) run the pre-PR check, then push and open or update the PR.
{where}
Environment: `export GIT_LFS_SKIP_SMUDGE=1` (do not download LFS blobs){sparse}. Never edit binary, generated or vendored files, never touch secrets (.env, keys), and never commit build artifacts or caches (`__pycache__`, `*.pyc`, `node_modules`, `dist`, `target`, …): run `git status` before committing and stage only the files you intentionally changed.
Pre-PR check. {check_section(check_cmd)}
Dirty-base rule: if the check fails because of problems that existed BEFORE your edits in files related to the task, fix them minimally yourself and list them in the PR description as `Fixed pre-existing issue: <what and where>`. Open or update a PR only when the check passes (or no check is configured).
PR description for reviewers: summary, changed files, behavior or data changes (flags, schemas, IDs), a checklist of what to verify manually, and the check result.
End every answer with a short report: what you checked, what you changed, the PR link, what can be done next, and a line `CHECK: OK|FAIL|SKIPPED`.
---
{text}"""
