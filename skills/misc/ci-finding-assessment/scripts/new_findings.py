#!/usr/bin/env python3
"""List the scanner findings a merge request introduces, via glab.

  new_findings.py <mr-iid> [-R group/project] [--json] [--pipeline ID]

Run from inside the repo (glab resolves :id from the git remote) or pass -R. Prints the pre-existing
count and each new finding; see GITLAB.md for the matching rules this implements.
Exit codes: 0 done (zero or more new findings), 2 glab or API error.
"""

import argparse
import json
import subprocess
import sys
from urllib.parse import quote


def api(path: str, repo: str | None, paginate: bool = False) -> list | dict:
    cmd = ["glab", "api", path]
    if paginate:
        cmd.append("--paginate")
    if repo:
        cmd += ["-R", repo]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        sys.exit(
            f"glab api failed for {path}: {proc.stderr.strip() or proc.stdout.strip()}"
        )
    text = proc.stdout.strip()
    if not text:
        return []
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # --paginate prints one JSON array per page back to back
        decoder, pos, merged = json.JSONDecoder(), 0, []
        while pos < len(text):
            chunk, end = decoder.raw_decode(text, pos)
            merged.extend(chunk if isinstance(chunk, list) else [chunk])
            pos = end
            while pos < len(text) and text[pos].isspace():
                pos += 1
        return merged


def key(report_type: str, name: str, location: dict) -> tuple:
    dep = (location or {}).get("dependency") or {}
    return (
        report_type,
        name,
        (location or {}).get("file"),
        (dep.get("package") or {}).get("name"),
        dep.get("version"),
    )


def pipeline_findings(pipeline_id: int, repo: str | None) -> list[dict]:
    return api(
        f"projects/:id/vulnerability_findings?pipeline_id={pipeline_id}&per_page=100",
        repo,
        True,
    )  # type: ignore[return-value]


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("mr", type=int, help="merge request iid")
    parser.add_argument(
        "-R", "--repo", help="group/project, when not run inside the repo"
    )
    parser.add_argument(
        "--json", action="store_true", help="print the new findings as JSON"
    )
    parser.add_argument(
        "--pipeline",
        type=int,
        help="assess this pipeline id instead of the MR's newest",
    )
    args = parser.parse_args()

    mr = api(f"projects/:id/merge_requests/{args.mr}", args.repo)
    target = mr["target_branch"]  # type: ignore[index]
    # A stacked MR targets the branch below it, which already holds that layer's findings.
    base = api("projects/:id", args.repo)["default_branch"]  # type: ignore[index]
    pipelines = api(f"projects/:id/merge_requests/{args.mr}/pipelines", args.repo)
    if args.pipeline:
        pipelines = [p for p in pipelines if p["id"] == args.pipeline]  # type: ignore[union-attr]
    if not pipelines:
        sys.exit(f"MR {args.mr} has no matching pipeline")
    mr_pipeline = pipelines[0]  # type: ignore[index]
    findings = pipeline_findings(mr_pipeline["id"], args.repo)

    baseline: set[tuple] = set()
    notes = []
    branch = api(f"projects/:id/repository/branches/{quote(base, safe='')}", args.repo)
    head = branch["commit"]["id"]  # type: ignore[index]
    base_pipes = api(
        f"projects/:id/pipelines?ref={quote(base, safe='')}&sha={head}&per_page=1",
        args.repo,
    )
    if base_pipes:
        baseline |= {
            key(f["report_type"], f["name"], f.get("location"))
            for f in pipeline_findings(base_pipes[0]["id"], args.repo)
        }  # type: ignore[index]
    else:
        notes.append(
            f"no pipeline on {base}@{head[:8]}; baseline is the vulnerability records alone"
        )

    records = api(
        "projects/:id/vulnerabilities?per_page=100&state[]=detected&state[]=confirmed&state[]=dismissed&state[]=resolved",
        args.repo,
        True,
    )
    for rec in records:  # type: ignore[union-attr]
        loc = (rec.get("finding") or {}).get("location") or {}
        baseline.add(key(rec["report_type"], rec["title"], loc))

    new, old = [], 0
    for f in findings:
        if key(f["report_type"], f["name"], f.get("location")) in baseline:
            old += 1
            continue
        dep = (f.get("location") or {}).get("dependency") or {}
        new.append(
            {
                "category": f["report_type"],
                "name": f["name"],
                "severity": f["severity"],
                "file": (f.get("location") or {}).get("file"),
                "line": (f.get("location") or {}).get("start_line"),
                "package": f"{(dep.get('package') or {}).get('name')}@{dep.get('version')}"
                if dep
                else None,
                "cve": next(
                    (
                        i["external_id"]
                        for i in f["identifiers"]
                        if i["external_type"] == "cve"
                    ),
                    None,
                ),
                "rule": next(
                    (
                        i["external_id"]
                        for i in f["identifiers"]
                        if i["external_type"] in ("semgrep_id", "gitleaks_rule_id")
                    ),
                    None,
                ),
                "description": (f.get("description") or "").strip(),
                "solution": f.get("solution"),
            }
        )

    if args.json:
        print(
            json.dumps(
                {
                    "pipeline": mr_pipeline["id"],
                    "sha": mr_pipeline.get("sha"),
                    "pre_existing": old,
                    "new": new,
                    "notes": notes,
                },
                indent=2,
            )
        )
        return 0
    print(
        f"MR {args.mr}: pipeline {mr_pipeline['id']} ({mr_pipeline['status']}) at {str(mr_pipeline.get('sha'))[:8]}, target {target}, baseline {base}"
    )
    print(f"{len(findings)} findings, {old} pre-existing (dropped), {len(new)} new")
    for note in notes:
        print(f"note: {note}")
    for n, f in enumerate(new, 1):
        where = f"{f['file']}:{f['line']}" if f["line"] else f["file"]
        extra = " ".join(x for x in (f["package"], f["cve"], f["rule"]) if x)
        print(
            f"\n{n}. [{f['category']}] {f['name']} ({f['severity']}) at {where} {extra}".rstrip()
        )
        print(
            "   " + f["description"].splitlines()[0][:200] if f["description"] else ""
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
