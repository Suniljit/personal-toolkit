# GitLab mechanics

Commands for the `ci-finding-assessment` skill's Collect phase, all through `glab`. `scripts/new_findings.py` runs everything below in one call; this file is the reference it implements. Flag and subcommand names drift between `glab` versions — confirm with `glab api --help` before trusting the exact syntax below. Run from inside the repo, or pass `-R <owner/repo>`. Add `--paginate` to every list call.

## Pulling the MR's findings

1. Latest pipeline for the MR: `glab api projects/:id/merge_requests/<iid>/pipelines` — newest first; take the first entry's `id`.
2. Its findings, every scanner in one list: `glab api "projects/:id/vulnerability_findings?pipeline_id=<id>&per_page=100" --paginate`.

Per finding: `report_type` (`dependency_scanning`, `sast`, `container_scanning`, `secret_detection`), `name`, `severity`, `description`, `solution`, `links`, `location` (`file`, and for dependency and container findings `dependency.package.name` and `dependency.version`), `identifiers` (`external_type: "cve"` carries the CVE id), `state`.

The scanner jobs' artifact zips are not the source: the dependency-scanning job uploads only an SBOM, with no findings report, and its findings exist only in this API.

## Isolating findings this MR introduces

A finding is pre-existing if it matches either baseline below. Match on `report_type` + `name` + (`location.file`, or `dependency.package.name` + `dependency.version`). Never match on `id` or `uuid`: they change on every pipeline.

1. **Default branch's latest pipeline:** the default branch (`default_branch` from `glab api projects/:id`), never the MR's target: a stacked MR targets the branch below it, which already carries that layer's findings. Its HEAD commit from `glab api projects/:id/repository/branches/<default>`, that commit's pipeline from `glab api "projects/:id/pipelines?ref=<default>&sha=<head>&per_page=1"`, then its findings with the call above.
2. **Default-branch vulnerability records:** `glab api "projects/:id/vulnerabilities?per_page=100&state[]=detected&state[]=confirmed&state[]=dismissed&state[]=resolved" --paginate`. Per record: `title` (the finding's `name`), `report_type`, `finding.location`. Both baselines are needed because a continuous scan records an advisory published after the default branch's last pipeline ran. Against baseline 1 alone, that finding looks new to the MR when it is not.

A finding in neither baseline is new. If the default branch has no matching pipeline, use baseline 2 alone and say so.
