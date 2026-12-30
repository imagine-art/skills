#!/usr/bin/env python3
"""Run the checks in .github/workflows/validate-skills.yml against the working tree.

The sync job calls this so it runs exactly the checks CI runs, without copying them. It only
understands plain `run:` steps plus the checkout and setup-python steps (the sync job does both
itself). Anything else in the workflow, such as ${{ }} expressions, env:, shell:, working-directory:,
if:, defaults: or another action, stops it with an error instead of being skipped.

Usage: python3 scripts/run-validate-checks.py   (needs PyYAML)
"""
import pathlib, subprocess, sys
import yaml

WORKFLOW = pathlib.Path(__file__).resolve().parent.parent / ".github/workflows/validate-skills.yml"
TOP_KEYS = {"name", "on", True, "jobs"}  # PyYAML reads the bare key `on` as True
JOB_KEYS = {"name", "runs-on", "steps"}
RUN_STEP_KEYS = {"name", "run"}
# Actions the sync job already performs before calling this script.
KNOWN_ACTIONS = {"actions/checkout": set(), "actions/setup-python": {"python-version"}}


def unsupported(where, what):
    sys.exit(f"::error::{WORKFLOW.name}: {where} uses {what}, which run-validate-checks.py does not support. "
             "Update the script before the sync can run these checks.")


def plan():
    wf = yaml.safe_load(WORKFLOW.read_text())
    if not isinstance(wf, dict):
        unsupported("the workflow", "a non-mapping root (expected a YAML mapping)")
    if extra := set(wf) - TOP_KEYS:
        unsupported("the workflow", sorted(map(str, extra)))
    steps = []
    for job_id, job in wf["jobs"].items():
        if extra := set(job) - JOB_KEYS:
            unsupported(f"job {job_id}", sorted(extra))
        for i, step in enumerate(job["steps"], 1):
            where = f"job {job_id}, step {i} ({step.get('name', step.get('uses', '?'))})"
            if "${{" in yaml.safe_dump(step):
                unsupported(where, "a ${{ }} expression")
            if "uses" in step:
                action, _, _ = step["uses"].partition("@")
                if action not in KNOWN_ACTIONS or set(step) - {"name", "uses", "with"} or set(step.get("with", {})) - KNOWN_ACTIONS[action]:
                    unsupported(where, f"uses: {step['uses']} with keys {sorted(set(step) | set(step.get('with', {})))}")
                want = str(step.get("with", {}).get("python-version", ""))
                have = f"{sys.version_info.major}.{sys.version_info.minor}"
                if want and want != have:
                    unsupported(where, f"python-version {want} (this job runs Python {have})")
                continue
            if extra := set(step) - RUN_STEP_KEYS:
                unsupported(where, sorted(extra))
            steps.append((step.get("name", "check"), step["run"]))
    if not steps:
        unsupported("the workflow", "no run steps")
    return steps


def main():
    steps = plan()  # validate the whole file before running anything
    for name, script in steps:
        print(f"::group::{name}", flush=True)
        # GitHub's default shell for run: steps on Linux
        subprocess.run(["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", script], check=True)
        print("::endgroup::", flush=True)
    print(f"All {len(steps)} validate-skills checks passed")


if __name__ == "__main__":
    main()
